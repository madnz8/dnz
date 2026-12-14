"""Elenca le voci aperte di deferred-work.md (formato `### DW-<n>:` di bmad-loop) di un'epic.

Uso: python3 -I select_deferred.py <epic> [--ledger PERCORSO] [--runs CARTELLA]
                                         [--board PERCORSO | --tickets PERCORSO]
                                         [--exclude TESTO ...]

Una voce è dell'epic N quando `source_spec:` o `origin:` nominano una sua storia o l'epic
stessa (`spec-N-…`, `N-M-slug`, `story N-M`, `epic-N`, `Epic N`, `epica N`). Una voce nata da
un altro rinvio e senza epic sua eredita le epic delle voci da cui viene, anche su più livelli:
il rimando è `DW-24` nell'`origin:`, `spec-dw-24-…` nella `source_spec:`, oppure
`spec-dw-<nome-del-gruppo>.md` (in v7 `plan-dw-…`), che si risolve con i `triage.json` e gli
eventi `bundle-start` dei `journal.jsonl` dei giri di bmad-loop (`--runs`, di default
`.bmad-loop/runs`). Un'azione della retro copiata da bmad-loop (`origin: retro action item
epic-N-retro-item-…`) è solo dell'epic N, anche se il testo dell'azione ne nomina altre. Le voci che citano l'epic solo in `reason:` o
`location:` sono «dubbie» e non vanno mai nello sweep da sole.

In BMAD v6 controlla anche la board (`sprint-status.yaml`, `--board`): le azioni della retro dell'epic in
`action_items:` (di default `sprint-status.yaml` accanto al registro) con un `id` e non `done` che non sono ancora nel registro (nessuna voce con
`origin: retro action item <id>`, di qualunque stato). Sono quelle che `bmad-loop` copia nel
registro all'inizio di un giro di sweep nuovo, con gli stessi criteri. Le azioni senza `id`
`bmad-loop` non le copia mai: si contano a parte.

In un progetto BMAD v7 (`--tickets`, il `tickets.toml` dell'initiative) l'epic è il suo `id`
in quel file, e una voce è sua quando `source_spec:` o `origin:` contengono il suo slug come
parola intera (`tickets/<slug>/…`, `<slug>-retrospective.md`), oppure `E<N>` / `epic N`. I
numeri dentro uno slug (`epic-70-30-…`) non contano. Il registro di default diventa
`deferred-work.md` dell'initiative. In v7 non c'è board, e `bmad-loop` non copia le azioni della
retro: lo script conta le voci dell'epic che vengono dalla retro, di qualunque stato.

Una voce è aperta se il suo `status:` comincia con `open`, come per bmad-loop. Accanto a ogni
voce: `[retro]` se viene dalla retro, `[decision: …]` e `[non-work: …]` se una persona ha già
scelto o l'ha segnata come non-lavoro.

`--exclude` toglie le voci il cui `origin:` contiene quel testo: serve ai repo con track che
hanno numeri di epic omonimi (il repo lo dice nel suo CLAUDE.md).

Il registro può contenere byte NUL: si legge in binario, si decodifica con errors="replace" e i
NUL si tolgono. Esce con 1 se il registro manca, non si legge o non ha voci DW, con 2 per un
errore negli argomenti. Serve Python 3.9 o successivo.
"""
import argparse
import json
import re
import sys
from dataclasses import dataclass
from pathlib import Path
from types import MappingProxyType
from typing import Mapping, Optional

DEFAULT_LEDGER = "_bmad-output/implementation-artifacts/deferred-work.md"
DEFAULT_RUNS = ".bmad-loop/runs"
MAX_ORPHANS_LISTED = 30
DECISION_NOTE_CHARS = 60

HEADING = re.compile(r"### (DW-\d+):(?:[ \t]+(.*))?$")
ANY_HEADING = re.compile(r"#{1,6}[ \t]")
FIELD = re.compile(r"([a-z_-]+): (.*)")
EPIC_NAMED = re.compile(r"\bepica?[- ](\d+)\b", re.IGNORECASE)
EPIC_STRUCTURED = [
    re.compile(r"\bspec-(\d+)-\d"),
    re.compile(r"(?<![\w-])(\d+)-\d+-[a-z]"),
    re.compile(r"\bstory (\d+)[-.]\d", re.IGNORECASE),
    EPIC_NAMED,
]
EPIC_LOOSE = [EPIC_NAMED, re.compile(r"\bstory (\d+)\.\d", re.IGNORECASE)]
PARENT_IN_ORIGIN = re.compile(r"\bDW-(\d+)\b")
PARENT_IN_SPEC = re.compile(r"\bdw-(\d+)(?![a-z0-9])", re.IGNORECASE)
BUNDLE_SPEC = re.compile(r"\b(?:spec|plan)-dw-([a-z0-9][a-z0-9-]*?)\.md")
TOP_KEY = re.compile(r"[^\s#-][^:]*:")
ITEM_START = re.compile(r"(\s*)- ")
ITEM_KEY = re.compile(r"\s*(?:- )?(id|epic|status):[ \t]*(.*?)\s*$")
QUOTED = re.compile(r"""("[^"]*"|'[^']*')""")
COMMENT = re.compile(r"\s+#.*$")
RETRO_ID_EPIC = re.compile(r"epic-(\d+)-retro-item-")
RETRO_ORIGIN = "retro action item "
RETRO_ITEM_ORIGIN = re.compile(r"\s*retro action item epic-(\d+)-retro-item-")
RETRO_MARK = re.compile(r"(?<![a-z])retro(?![a-z])|-retrospective\b", re.IGNORECASE)
V7_NUMBERED = [
    re.compile(r"\bE0*(\d+)\b"),
    re.compile(r"\bepica? (\d+)\b", re.IGNORECASE),
]
TOML_TABLE = re.compile(r"\[")
TOML_EPIC = re.compile(r"\[\[\s*epic\s*\]\]")
TOML_KEY = re.compile(r"""\s*(id|slug)\s*=\s*(?:(\d+)|"([^"]*)"|'([^']*)')\s*(?:#.*)?$""")


@dataclass(frozen=True)
class Entry:
    id: str
    title: str
    fields: Mapping[str, str]

    def get(self, name: str) -> str:
        return self.fields.get(name, "")

    @property
    def is_open(self) -> bool:
        return self.get("status").split()[:1] == ["open"]

    @property
    def is_retro(self) -> bool:
        return bool(RETRO_MARK.search(self.get("origin") + " " + self.get("source_spec")))


def parse(text: str) -> list[Entry]:
    entries: list[Entry] = []
    current: Optional[tuple[str, str, dict[str, str]]] = None

    def close() -> None:
        if current is not None:
            entries.append(Entry(current[0], current[1], MappingProxyType(current[2])))

    for line in text.replace("\x00", "").split("\n"):
        line = line.rstrip("\r")
        heading = HEADING.match(line)
        if heading:
            close()
            current = (heading.group(1), (heading.group(2) or "").strip(), {})
            continue
        if ANY_HEADING.match(line):
            close()
            current = None
            continue
        found = FIELD.match(line)
        if current is not None and found:
            current[2].setdefault(found.group(1), found.group(2))
    close()
    return entries


def bundles_in(data: object) -> dict[str, list[str]]:
    """I gruppi di un triage.json; quelli senza nome o malformati si saltano."""
    if not isinstance(data, dict):
        return {}
    result = data.get("result", data)
    found = result.get("bundles", []) if isinstance(result, dict) else []
    bundles: dict[str, list[str]] = {}
    for bundle in found if isinstance(found, list) else []:
        if not isinstance(bundle, dict) or not isinstance(bundle.get("name"), str):
            continue
        ids = bundle.get("dw_ids", [])
        bundles.setdefault(bundle["name"], []).extend(
            i for i in (ids if isinstance(ids, list) else []) if isinstance(i, str))
    return bundles


def started_bundles(text: str) -> dict[str, list[str]]:
    """I gruppi partiti davvero, dagli eventi `bundle-start` di un journal.jsonl: il nome è la
    `story_key` senza `dw-`, ed è quello del piano, che il triage a volte chiama in un altro
    modo. Le righe che non sono JSON si saltano."""
    bundles: dict[str, list[str]] = {}
    for row in text.splitlines():
        try:
            event = json.loads(row)
        except ValueError:
            continue
        if not isinstance(event, dict) or event.get("kind") != "bundle-start":
            continue
        key, ids = event.get("story_key"), event.get("dw_ids")
        if not isinstance(key, str) or not key.startswith("dw-"):
            continue
        bundles[key[3:]] = [i for i in (ids if isinstance(ids, list) else []) if isinstance(i, str)]
    return bundles


def read_bundles(runs: Path) -> dict[str, list[str]]:
    """Nome del gruppo -> id DW, dai triage.json e dai journal.jsonl dei giri in ordine di data:
    se due giri usano lo stesso nome, vale il più recente. Un file illeggibile si salta, e lo si
    dice su stderr."""
    bundles: dict[str, list[str]] = {}
    for run in sorted(p for p in runs.iterdir() if p.is_dir()) if runs.is_dir() else []:
        triage, journal = run / "triage.json", run / "journal.jsonl"
        try:
            if triage.is_file():
                bundles.update(bundles_in(json.loads(triage.read_text(encoding="utf-8-sig"))))
        except (OSError, ValueError) as err:
            print(f"triage illeggibile, saltato: {triage} ({err})", file=sys.stderr)
        try:
            if journal.is_file():
                bundles.update(started_bundles(
                    journal.read_text(encoding="utf-8", errors="replace")))
        except OSError as err:
            print(f"journal illeggibile, saltato: {journal} ({err})", file=sys.stderr)
    return bundles


def numbers(patterns: list[re.Pattern], text: str) -> frozenset[int]:
    return frozenset(int(n) for p in patterns for n in p.findall(text))


def read_epics(text: str) -> dict[int, str]:
    """`id` -> `slug` delle tabelle `[[epic]]` di un tickets.toml. Basta un sottoinsieme di TOML:
    chiavi `id` e `slug` su una riga, nella tabella `[[epic]]` che le contiene."""
    epics: dict[int, str] = {}
    current: Optional[dict[str, str]] = None

    def close() -> None:
        if current and current.get("id", "").isdigit() and current.get("slug"):
            epics[int(current["id"])] = current["slug"]

    for raw in text.split("\n"):
        row = raw.rstrip("\r")
        if TOML_TABLE.match(row):
            close()
            current = {} if TOML_EPIC.match(row) else None
            continue
        found = TOML_KEY.match(row)
        if current is not None and found:
            value = next(g for g in found.groups()[1:] if g is not None)
            current.setdefault(found.group(1), value)
    close()
    return epics


@dataclass(frozen=True)
class Scheme:
    """Come si riconosce un'epic: per numero (v6) o per slug e `id` (v7, `slugs` non vuoto)."""
    slugs: Mapping[int, "re.Pattern[str]"] = MappingProxyType({})

    @classmethod
    def v7(cls, epics: Mapping[int, str]) -> "Scheme":
        return cls(MappingProxyType({
            n: re.compile(r"(?<![\w-])" + re.escape(slug) + r"(?=$|-retrospective\b|[^\w-])")
            for n, slug in epics.items()}))

    def epics(self, text: str, loose: bool = False) -> frozenset[int]:
        if not self.slugs:
            return numbers(EPIC_LOOSE if loose else EPIC_STRUCTURED, text)
        found = {n for n, slug in self.slugs.items() if slug.search(text)}
        found |= numbers(V7_NUMBERED, text) & self.slugs.keys()
        return frozenset(found)


def own_epics(entry: Entry, scheme: Scheme) -> frozenset[int]:
    """L'epic di un'azione della retro copiata da bmad-loop sta solo nel suo id: il resto dell'id
    è il testo dell'azione, che può nominare altre epic."""
    item = RETRO_ITEM_ORIGIN.match(entry.get("origin"))
    if item:
        return frozenset({int(item.group(1))})
    return scheme.epics(entry.get("source_spec") + " " + entry.get("origin"))


def parents(entry: Entry, bundles: Mapping[str, list[str]]) -> list[str]:
    spec = entry.get("source_spec")
    ids = [f"DW-{n}" for n in PARENT_IN_ORIGIN.findall(entry.get("origin"))]
    ids += [f"DW-{n}" for n in PARENT_IN_SPEC.findall(spec)]
    for name in BUNDLE_SPEC.findall(spec):
        ids += bundles.get(name, [])
    return [i for i in dict.fromkeys(ids) if i != entry.id]


def inherited_epics(entry: Entry, ctx: "Context", seen: frozenset[str] = frozenset()
                    ) -> tuple[frozenset[int], list[str]]:
    """Le epic delle voci da cui la voce è nata, risalendo finché una ne ha di sue, e i
    rimandi diretti che le hanno portate."""
    found: set[int] = set()
    via: list[str] = []
    for parent_id in parents(entry, ctx.bundles):
        parent = ctx.by_id.get(parent_id)
        if parent is None or parent_id in seen or parent_id in ctx.excluded:
            continue
        epics = (own_epics(parent, ctx.scheme)
                 or inherited_epics(parent, ctx, seen | {entry.id})[0])
        if epics:
            found |= epics
            via.append(parent_id)
    return frozenset(found), via


@dataclass(frozen=True)
class Context:
    by_id: Mapping[str, Entry]
    excluded: frozenset[str]
    bundles: Mapping[str, list[str]]
    scheme: Scheme


def notes_for(entry: Entry, epic: int, epics: frozenset[int], via: list[str]) -> list[str]:
    notes = []
    if via:
        notes.append("via " + ", ".join(via))
    others = sorted(epics - {epic})
    if others:
        notes.append("anche epic " + ", ".join(map(str, others)))
    if entry.is_retro:
        notes.append("retro")
    for field in ("decision", "non-work"):
        value = entry.get(field).strip()
        if value:
            notes.append(f"{field}: " + value[:DECISION_NOTE_CHARS])
    return notes


def classify(entries: list[Entry], epic: int, exclude: list[str],
             bundles: Mapping[str, list[str]], scheme: Scheme) -> dict:
    ctx = Context(
        by_id={e.id: e for e in entries},
        excluded=frozenset(e.id for e in entries if any(x in e.get("origin") for x in exclude)),
        bundles=bundles,
        scheme=scheme,
    )
    result = {"certe": [], "dubbie": [], "orfane": [], "escluse": 0}
    for e in entries:
        if not e.is_open:
            continue
        if e.id in ctx.excluded:
            result["escluse"] += 1
            continue
        epics, via = own_epics(e, scheme), []
        if not epics:
            epics, via = inherited_epics(e, ctx)
        if epic in epics:
            result["certe"].append((e, notes_for(e, epic, epics, via)))
        elif epic in scheme.epics(e.get("reason") + " " + e.get("location"), loose=True):
            result["dubbie"].append((e, notes_for(e, epic, frozenset({epic}), [])))
        if not epics:
            result["orfane"].append(e)
    return result


def scalar(value: str) -> str:
    """Un valore YAML su una riga: tra virgolette vale il contenuto, altrimenti si toglie il
    commento in coda (` # …`)."""
    quoted = QUOTED.match(value)
    if quoted:
        return quoted.group(1)[1:-1]
    return COMMENT.sub("", value).strip()


def action_items(text: str) -> list[dict[str, str]]:
    """Gli elementi di `action_items:` in cima alla board, con i soli campi id, epic e status.
    Basta un sottoinsieme di YAML: lo script non ha dipendenze, e le righe di continuazione di
    `action:` non hanno chiavi che interessano."""
    items: list[dict[str, str]] = []
    inside = False
    indent = None
    for raw in text.split("\n"):
        row = raw.rstrip("\r")
        if TOP_KEY.match(row):
            inside = row.startswith("action_items:")
            continue
        if not inside or not row.strip():
            continue
        start = ITEM_START.match(row)
        if start and indent is None:
            indent = start.group(1)
        is_item = bool(start) and start.group(1) == indent
        if is_item:
            items.append({})
        found = ITEM_KEY.match(row)
        key_indent = len(indent or "") + 2
        at_key = is_item or (len(row) - len(row.lstrip()) == key_indent)
        if items and found and at_key:
            items[-1].setdefault(found.group(1), scalar(found.group(2)))
    return items


def item_epic(item: Mapping[str, str]) -> Optional[int]:
    if item.get("epic", "").isdigit():
        return int(item["epic"])
    found = RETRO_ID_EPIC.match(item.get("id", ""))
    return int(found.group(1)) if found else None


def retro_check(board: Path, entries: list[Entry], epic: int) -> list[str]:
    """Le righe del rapporto sulle azioni della retro dell'epic: da copiare e senza id."""
    if not board.is_file():
        return [f"Retro: board non trovata ({board}): nessuna azione da controllare"]
    try:
        text = board.read_text(encoding="utf-8", errors="replace")
    except OSError as err:
        return [f"Retro: board illeggibile ({board}: {err}): azioni non controllate"]
    mine = [i for i in action_items(text) if item_epic(i) == epic]
    filed = {e.get("origin").strip() for e in entries}
    missing = [i["id"] for i in mine
               if i.get("id") and i.get("status", "").casefold() != "done"
               and RETRO_ORIGIN + i["id"] not in filed]
    no_id = sum(1 for i in mine if not i.get("id"))
    return [
        f"Retro da copiare nel registro: {len(missing)}"
        + (f" ({', '.join(missing)})" if missing else ""),
        f"Retro senza id, che bmad-loop non copia: {no_id}",
    ]


def retro_v7(entries: list[Entry], epic: int, scheme: Scheme) -> list[str]:
    """In v7 non c'è board: le azioni della retro entrano nel registro solo se qualcuno le
    scrive. Si contano le voci dell'epic che vengono dalla retro, di qualunque stato."""
    mine = [e.id for e in entries
            if epic in own_epics(e, scheme)
            and e.is_retro]
    return [
        "Retro: v7, nessuna board: bmad-loop non copia le azioni nel registro",
        f"Voci della retro dell'epic nel registro: {len(mine)}"
        + (f" ({', '.join(mine)})" if mine else ""),
    ]


def line(entry: Entry, notes: list[str]) -> str:
    parts = [entry.id, entry.get("severity") or "?", entry.title]
    parts += [f"[{n}]" for n in notes]
    return "\t".join(p.replace("\t", " ") for p in parts)


def report(path: Path, entries: list[Entry], result: dict, retro: list[str]) -> str:
    open_count = sum(e.is_open for e in entries)
    out = [f"Registro: {path}: {len(entries)} voci DW, {open_count} aperte",
           f"Escluse da --exclude: {result['escluse']}", *retro, ""]
    for kind in ("certe", "dubbie"):
        out.append(f"## {kind} ({len(result[kind])})")
        out += [line(e, notes) for e, notes in result[kind]]
        out.append("")
    orphans = [e.id for e in result["orfane"]]
    listed = ", ".join(orphans[:MAX_ORPHANS_LISTED])
    if len(orphans) > MAX_ORPHANS_LISTED:
        listed += f", … altre {len(orphans) - MAX_ORPHANS_LISTED}"
    out.append(f"Di nessuna epic: {len(orphans)} voci aperte" + (f" ({listed})" if orphans else ""))
    out.append("ids certe: " + ",".join(e.id for e, _ in result["certe"]))
    return "\n".join(out)


def main() -> int:
    parser = argparse.ArgumentParser(description="Voci aperte di deferred-work.md di un'epic.")
    parser.add_argument("epic", type=int, help="numero dell'epic")
    parser.add_argument("--ledger", help="percorso del registro (di default quello di v6, "
                        "o quello dell'initiative con --tickets)")
    parser.add_argument("--runs", default=DEFAULT_RUNS,
                        help="cartella dei giri di bmad-loop, per i nomi dei gruppi")
    parser.add_argument("--board", help="sprint-status.yaml, per le azioni della retro (v6; "
                        "di default accanto al registro)")
    parser.add_argument("--tickets", help="tickets.toml dell'initiative: progetto BMAD v7")
    parser.add_argument("--exclude", action="append", default=[],
                        help="testo dell'origin: che toglie la voce (ripetibile)")
    args = parser.parse_args()
    if any(not x for x in args.exclude):
        parser.error("--exclude vuoto escluderebbe ogni voce")
    if args.tickets and args.board:
        parser.error("--board è di BMAD v6, --tickets di v7: non insieme")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    scheme = Scheme()
    if args.tickets:
        tickets = Path(args.tickets)
        try:
            epics = read_epics(tickets.read_text(encoding="utf-8", errors="replace"))
        except OSError as err:
            print(f"tickets.toml illeggibile: {tickets} ({err})", file=sys.stderr)
            return 1
        if args.epic not in epics:
            print(f"l'epic {args.epic} non è fra gli [[epic]] di {tickets} "
                  f"(id presenti: {', '.join(map(str, sorted(epics))) or 'nessuno'})",
                  file=sys.stderr)
            return 1
        scheme = Scheme.v7(epics)
    default_ledger = (Path(args.tickets).parent.parent / "deferred-work.md"
                      if args.tickets else Path(DEFAULT_LEDGER))
    path = Path(args.ledger) if args.ledger else default_ledger
    if not path.is_file():
        print(f"registro non trovato: {path}", file=sys.stderr)
        return 1
    try:
        raw = path.read_bytes()
    except OSError as err:
        print(f"registro illeggibile: {path} ({err})", file=sys.stderr)
        return 1
    entries = parse(raw.decode("utf-8", errors="replace"))
    if not entries:
        print(f"nessuna voce `### DW-<n>:` in {path}: non è il formato di bmad-loop",
              file=sys.stderr)
        return 1
    result = classify(entries, args.epic, args.exclude, read_bundles(Path(args.runs)), scheme)
    retro = (retro_v7(entries, args.epic, scheme) if args.tickets
             else retro_check(Path(args.board) if args.board
                              else path.parent / "sprint-status.yaml", entries, args.epic))
    print(report(path, entries, result, retro))
    return 0


if __name__ == "__main__":
    sys.exit(main())
