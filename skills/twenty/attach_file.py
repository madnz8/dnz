"""Carica un file come allegato di un'azienda o di un'opportunità in Twenty, e lo verifica.

Uso: python3 -I attach_file.py <file> --company <uuid> | --opportunity <uuid>
                               [--name "etichetta"] [--url ISTANZA] [--key-file PERCORSO]

L'istanza si cambia con `--url` o TWENTY_URL, il file della chiave con `--key-file` o
TWENTY_KEY_FILE. Di default è la stessa chiave dell'MCP `twenty` (ruolo `Agents`, nonostante il
nome del file). TWENTY_API_KEY non si legge apposta: su rings è la chiave Admin.

Prima di caricare guarda gli allegati della destinazione. Stesso nome e stesso contenuto: già
caricato, non fa niente. Stesso nome e contenuto diverso: si ferma. Dopo, rilegge l'allegato, lo
riscarica e confronta lo sha256.

Esce con 0 se l'allegato c'è ed è verificato, 1 per un errore senza un allegato confermato
(rilanciare è sicuro: se nel frattempo è stato creato, lo riconosce), 2 per un errore negli
argomenti, 3 se il nome è già preso da un contenuto diverso, 4 se l'allegato è stato creato ma la
verifica non è riuscita (ne stampa l'id: la chiave non può cancellarlo).

Non stampa mai la chiave né gli URL firmati. Serve Python 3.9 o successivo.
"""
import argparse
import hashlib
import http.client
import json
import os
import sys
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from urllib.parse import quote, urljoin, urlsplit

DEFAULT_URL = "https://rings.tail804bfb.ts.net:9445"
DEFAULT_KEY_FILE = "~/.config/twenty-api-key-ro"
# Campo `attachment.file`: identificativo di fabbrica di Twenty, uguale in ogni istanza.
FILE_FIELD_ID = "20202020-15db-460e-8166-c7b5d87ad4be"
PAGE_SIZE = 60
API_TIMEOUT = 30
TRANSFER_TIMEOUT = 600
CHUNK = 1024 * 1024
LOOPBACK = {"127.0.0.1", "localhost", "::1"}

EXIT_ERROR = 1
EXIT_NAME_TAKEN = 3
EXIT_UNVERIFIED = 4

CREATE_UPLOAD = (
    "mutation($f:String!,$s:Float!,$u:String){ createFileUpload(filename:$f,size:$s,"
    "fileFolder:FilesField,fieldMetadataUniversalIdentifier:$u)"
    "{ fileId uploadUrl contentType } }"
)
COMPLETE_UPLOAD = "mutation($id:String!){ completeFileUpload(fileId:$id){ id } }"


class TwentyError(Exception):
    """Errore da mostrare così com'è, senza chiave né URL firmati."""


class MismatchError(TwentyError):
    """L'allegato si legge, ma non è quello che doveva essere."""


# HTTPException non è un OSError. Del testo di queste eccezioni non si stampa niente: InvalidURL
# contiene l'URL intero, token compreso.
READ_ERRORS = (OSError, ValueError, http.client.HTTPException)


class NoRedirect(urllib.request.HTTPRedirectHandler):
    """Un redirect porterebbe la chiave o i byte del cliente a un altro indirizzo."""

    def redirect_request(self, *args, **kwargs):
        return None


OPENER = urllib.request.build_opener(NoRedirect)


def send(request, step, timeout):
    try:
        return OPENER.open(request, timeout=timeout)
    except urllib.error.HTTPError as err:
        if err.code in (401, 403):
            hint = "chiave non valida" if err.code == 401 else "il ruolo della chiave non lo permette"
            raise TwentyError(f"{step}: {err.code}, {hint}. Fermati qui, senza provare altre chiavi.")
        raise TwentyError(f"{step}: Twenty risponde {err.code}")
    except (urllib.error.URLError, OSError) as err:
        reason = getattr(err, "reason", err)
        raise TwentyError(f"{step}: Twenty non raggiungibile ({reason}). La tailnet è attiva?")
    except (ValueError, http.client.HTTPException) as err:
        raise TwentyError(f"{step}: risposta o indirizzo non validi ({type(err).__name__})")


class Twenty:
    def __init__(self, url, key):
        self.url = url.rstrip("/")
        self._key = key

    def _call(self, path, step, payload=None):
        data = None if payload is None else json.dumps(payload).encode()
        headers = {"Authorization": f"Bearer {self._key}", "Content-Type": "application/json"}
        request = urllib.request.Request(self.url + path, data=data, headers=headers)
        try:
            with send(request, step, API_TIMEOUT) as response:
                body = json.loads(response.read())
        except READ_ERRORS as err:
            raise TwentyError(f"{step}: risposta interrotta o non leggibile ({type(err).__name__})")
        if not isinstance(body, dict):
            raise TwentyError(f"{step}: risposta inattesa")
        if body.get("errors"):
            first = body["errors"][0]
            code = (first.get("extensions") or {}).get("code", "")
            raise TwentyError(f"{step}: {first.get('message', 'errore')} {code}".rstrip())
        return body

    def graphql(self, query, variables, step):
        return self._call("/metadata", step, {"query": query, "variables": variables})["data"]

    def target_name(self, kind, target_id):
        plural = {"company": "companies", "opportunity": "opportunities"}[kind]
        step = f"lettura della destinazione ({kind} {target_id})"
        return self._call(f"/rest/{plural}/{target_id}?depth=0", step)["data"][kind]["name"]

    def attachments(self, target_field, target_id):
        base = f"/rest/attachments?depth=0&limit={PAGE_SIZE}&filter={target_field}%5Beq%5D:{target_id}"
        found, cursor = [], None
        while True:
            path = base if cursor is None else f"{base}&starting_after={quote(cursor, safe='')}"
            body = self._call(path, "lettura degli allegati")
            found = found + body["data"]["attachments"]
            page = body.get("pageInfo") or {}
            if not page.get("hasNextPage"):
                return found
            if not page.get("endCursor") or page["endCursor"] == cursor:
                raise TwentyError("lettura degli allegati: elenco incompleto")
            cursor = page["endCursor"]

    def attachment(self, attachment_id):
        path = f"/rest/attachments/{attachment_id}?depth=0"
        return self._call(path, "rilettura dell'allegato")["data"]["attachment"]

    def upload(self, path):
        size = path.stat().st_size
        variables = {"f": path.name, "s": size, "u": FILE_FIELD_ID}
        ticket = self.graphql(CREATE_UPLOAD, variables, "richiesta di caricamento")["createFileUpload"]
        # L'URL è già firmato: la chiave non si manda.
        with path.open("rb") as content:
            request = urllib.request.Request(
                urljoin(self.url + "/", ticket["uploadUrl"]), data=content, method="PUT",
                headers={"Content-Type": ticket["contentType"], "Content-Length": str(size)})
            with send(request, "caricamento del file", TRANSFER_TIMEOUT):
                pass
        self.graphql(COMPLETE_UPLOAD, {"id": ticket["fileId"]}, "chiusura del caricamento")
        return ticket["fileId"]

    def create_attachment(self, name, file_id, target_field, target_id):
        payload = {"name": name, "file": [{"fileId": file_id, "label": name}], target_field: target_id}
        body = self._call("/rest/attachments", "creazione dell'allegato", payload)
        return body["data"]["createAttachment"]["id"]

    def content_hash(self, attachment):
        """None se l'allegato non ha un file."""
        files = attachment.get("file") or []
        if not files or not files[0].get("url"):
            return None
        digest, received = hashlib.sha256(), 0
        request = urllib.request.Request(urljoin(self.url + "/", files[0]["url"]))
        try:
            with send(request, "scaricamento dell'allegato", TRANSFER_TIMEOUT) as response:
                declared = response.headers.get("Content-Length")
                for chunk in iter(lambda: response.read(CHUNK), b""):
                    digest.update(chunk)
                    received += len(chunk)
        except READ_ERRORS as err:
            raise TwentyError(f"scaricamento dell'allegato interrotto ({type(err).__name__})")
        # Una connessione chiusa a metà qui non dà errore: senza questo sembrerebbe un altro file.
        if declared is not None and received != int(declared):
            raise TwentyError("scaricamento dell'allegato incompleto")
        return digest.hexdigest()


def file_hash(path):
    digest = hashlib.sha256()
    with path.open("rb") as content:
        for chunk in iter(lambda: content.read(CHUNK), b""):
            digest.update(chunk)
    return digest.hexdigest()


def read_key(key_file):
    path = Path(key_file).expanduser()
    try:
        key = path.read_text().strip()
    except (OSError, UnicodeDecodeError):
        key = ""
    if not key:
        raise TwentyError(
            f"manca la chiave di Twenty in {path}. Mettici la chiave di ruolo `Agents` (la stessa "
            "dell'MCP), oppure indica il file con --key-file o TWENTY_KEY_FILE.")
    return key


def check_url(url):
    try:
        parts = urlsplit(url)
        parts.port  # lancia ValueError se non è un numero
    except ValueError:
        raise TwentyError("istanza non valida: l'indirizzo non si legge")
    if parts.scheme == "https" and parts.hostname:
        return url
    if parts.scheme == "http" and parts.hostname in LOOPBACK:
        return url
    raise TwentyError(f"istanza non valida: {url}. Serve un indirizzo https.")


def verify(twenty, attachment_id, target_field, target_id, expected):
    saved = twenty.attachment(attachment_id)
    if saved.get(target_field) != target_id:
        raise MismatchError("l'allegato non è collegato alla destinazione giusta")
    if twenty.content_hash(saved) != expected:
        raise MismatchError("lo sha256 del file riscaricato non coincide con l'originale")


def run(args):
    path = Path(args.file)
    if not path.is_file():
        raise TwentyError(f"file non trovato: {path}")
    if path.stat().st_size == 0:
        raise TwentyError(f"il file è vuoto: {path}")
    twenty = Twenty(check_url(args.url), read_key(args.key_file))
    kind, target_id = ("company", args.company) if args.company else ("opportunity", args.opportunity)
    target_field = f"target{kind.capitalize()}Id"
    name = args.name or path.name
    expected = file_hash(path)

    print(f"Destinazione: {twenty.target_name(kind, target_id)} ({kind})")
    same_name = [a for a in twenty.attachments(target_field, target_id) if a.get("name") == name]
    for existing in same_name:
        if twenty.content_hash(existing) == expected:
            print(f"Già caricato, stesso contenuto: «{name}», allegato {existing['id']}")
            return 0
    if same_name:
        ids = ", ".join(a["id"] for a in same_name)
        print(f"errore: «{name}» c'è già con un contenuto diverso (allegato {ids}). "
              "Non ho caricato niente.", file=sys.stderr)
        return EXIT_NAME_TAKEN

    file_id = twenty.upload(path)
    attachment_id = twenty.create_attachment(name, file_id, target_field, target_id)
    try:
        verify(twenty, attachment_id, target_field, target_id, expected)
    except MismatchError as err:
        print(f"errore: allegato {attachment_id} creato ma sbagliato: {err}. "
              "Questa chiave non può cancellarlo: si toglie dalla UI.", file=sys.stderr)
        return EXIT_UNVERIFIED
    except Exception as err:  # l'allegato esiste: qualunque guasto deve dirne l'id
        reason = str(err) if isinstance(err, TwentyError) else type(err).__name__
        print(f"errore: allegato {attachment_id} creato ma non verificato: {reason}. "
              "Rilancia lo stesso comando: lo riconosce e lo controlla.", file=sys.stderr)
        return EXIT_UNVERIFIED
    print(f"Caricato e verificato: «{name}», allegato {attachment_id}, sha256 {expected}")
    return 0


def uuid_arg(value):
    try:
        return str(uuid.UUID(value))
    except ValueError:
        raise argparse.ArgumentTypeError(f"non è un uuid: {value}")


def parse_args(argv):
    parser = argparse.ArgumentParser(description="Carica e verifica un allegato in Twenty.")
    parser.add_argument("file")
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--company", type=uuid_arg, metavar="UUID")
    target.add_argument("--opportunity", type=uuid_arg, metavar="UUID")
    parser.add_argument("--name", help="etichetta dell'allegato (di default il nome del file)")
    parser.add_argument("--url", default=os.environ.get("TWENTY_URL") or DEFAULT_URL)
    parser.add_argument("--key-file", default=os.environ.get("TWENTY_KEY_FILE") or DEFAULT_KEY_FILE)
    return parser.parse_args(argv)


def main(argv=None):
    try:
        return run(parse_args(argv))
    except TwentyError as err:
        print(f"errore: {err}", file=sys.stderr)
    except (KeyError, TypeError, AttributeError, IndexError) as err:
        print(f"errore: risposta di Twenty in una forma inattesa ({type(err).__name__}). "
              "Rilancia lo stesso comando prima di concludere che il file non c'è.", file=sys.stderr)
    except OSError as err:
        print(f"errore: {err}", file=sys.stderr)
    return EXIT_ERROR


if __name__ == "__main__":
    sys.exit(main())
