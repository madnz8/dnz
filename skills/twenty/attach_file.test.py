"""Test di attach_file.py: `python3 skills/twenty/attach_file.test.py`.

Un Twenty finto su 127.0.0.1, con le forme di risposta viste sull'istanza vera. Lo script si chiama
da riga di comando, come fa la skill: si prova il contratto, non le funzioni interne.
"""
import json
import os
import subprocess
import sys
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

SCRIPT = Path(__file__).with_name("attach_file.py")
COMPANY = "11111111-1111-4111-8111-111111111111"
OPPORTUNITY = "22222222-2222-4222-8222-222222222222"
KEY = "chiave-di-prova"
TOKEN = "token-firmato"


class FakeTwenty(ThreadingHTTPServer):
    def __init__(self):
        super().__init__(("127.0.0.1", 0), Handler)
        self.files, self.attachments, self.calls = {}, [], []
        self.page_size, self.corrupt, self.deny, self.redirect = 60, False, None, False
        self.wrong_target, self.truncate, self.odd_reread, self.bad_url = False, False, None, False

    @property
    def url(self):
        return f"http://127.0.0.1:{self.server_port}"

    def add(self, name, content, field="targetCompanyId", target=COMPANY):
        file_id = f"file-{len(self.files)}"
        self.files[file_id] = content
        self.attachments.append({
            "id": f"att-{len(self.attachments)}", "name": name,
            "file": [{"fileId": file_id, "label": name, "url": f"{self.url}/file/{file_id}?token={TOKEN}"}],
            "targetCompanyId": None, "targetOpportunityId": None, field: target})
        return self.attachments[-1]


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def reply(self, body, status=200, headers=()):
        data = body if isinstance(body, bytes) else json.dumps(body).encode()
        self.send_response(status)
        for key, value in headers:
            self.send_header(key, value)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def body(self):
        return self.rfile.read(int(self.headers.get("Content-Length") or 0))

    def handle_any(self):
        s, url = self.server, urlsplit(self.path)
        data = self.body()
        s.calls.append((self.command, url.path, self.headers.get("Authorization")))
        if url.path.startswith("/file/"):
            content = s.files[url.path.rsplit("/", 1)[1]]
            if s.truncate:
                self.send_response(200)
                self.send_header("Content-Length", str(len(content)))
                self.end_headers()
                self.wfile.write(content[:3])
                return None
            return self.reply(content + b"x" if s.corrupt else content)
        if self.command == "PUT":
            s.files[url.path.rsplit("/", 1)[1]] = data
            return self.reply({})
        if s.redirect:
            return self.reply({}, 302, [("Location", f"{s.url}/altrove")])
        if self.headers.get("Authorization") != f"Bearer {KEY}":
            return self.reply({"statusCode": 401}, 401)
        if s.deny == (self.command, url.path):
            return self.reply({"statusCode": 403}, 403)
        if url.path == "/metadata":
            query = json.loads(data)
            if "createFileUpload" in query["query"]:
                file_id = f"file-{len(s.files)}"
                s.upload_vars = query["variables"]
                return self.reply({"data": {"createFileUpload": {
                    "fileId": file_id, "uploadUrl": f"{s.url}/upload/{file_id}?token={TOKEN}",
                    "contentType": "text/markdown"}}})
            return self.reply({"data": {"completeFileUpload": {"id": query["variables"]["id"]}}})
        if url.path == "/rest/attachments" and self.command == "POST":
            sent = json.loads(data)
            field = next(k for k in sent if k.startswith("target"))
            made = s.add(sent["name"], s.files[sent["file"][0]["fileId"]], field,
                         "altra" if s.wrong_target else sent[field])
            return self.reply({"data": {"createAttachment": {"id": made["id"]}}}, 201)
        if url.path == "/rest/attachments":
            params = parse_qs(url.query)
            field, target = params["filter"][0].split("[eq]:")
            rows = [a for a in s.attachments if a[field] == target]
            start = int(params.get("starting_after", ["0"])[0])
            end = start + s.page_size
            return self.reply({"data": {"attachments": rows[start:end]},
                               "pageInfo": {"hasNextPage": end < len(rows), "endCursor": str(end)}})
        if url.path.startswith("/rest/attachments/"):
            found = [a for a in s.attachments if a["id"] == url.path.rsplit("/", 1)[1]]
            if s.odd_reread == "cut":
                self.send_response(200)
                self.send_header("Content-Length", "500")
                self.end_headers()
                self.wfile.write(b'{"data"')
                return None
            if s.odd_reread:
                return self.reply(s.odd_reread)
            if s.bad_url:
                found[0]["file"][0]["url"] = f"{s.url}/file/con spazio?token={TOKEN}"
            return self.reply({"data": {"attachment": found[0]}})
        if url.path == f"/rest/companies/{COMPANY}":
            return self.reply({"data": {"company": {"name": "Azienda di prova"}}})
        if url.path == f"/rest/opportunities/{OPPORTUNITY}":
            return self.reply({"data": {"opportunity": {"name": "Trattativa di prova"}}})
        return self.reply({"statusCode": 404}, 404)

    do_GET = do_POST = do_PUT = handle_any


class AttachFileTest(unittest.TestCase):
    def setUp(self):
        self.server = FakeTwenty()
        threading.Thread(target=self.server.serve_forever, args=(0.02,), daemon=True).start()
        self.addCleanup(self.server.server_close)
        self.addCleanup(self.server.shutdown)
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)
        self.file = self.dir / "call-di-prova.md"
        self.file.write_bytes("Testo di prova, è finto.\n".encode())
        self.key = self.dir / "chiave"
        self.key.write_text(KEY + "\n")

    def attach(self, *args, target=("--company", COMPANY), env=None, url=None):
        done = subprocess.run(
            [sys.executable, "-I", str(SCRIPT), str(self.file), *target,
             "--url", url or self.server.url, "--key-file", str(self.key), *args],
            capture_output=True, text=True, timeout=30, env={**os.environ, **(env or {})})
        for secret in (KEY, TOKEN):
            self.assertNotIn(secret, done.stdout + done.stderr)
        self.assertNotIn("Traceback", done.stderr)
        return done

    def writes(self):
        return [c for c in self.server.calls if c[0] != "GET"]

    def test_uploads_and_verifies_on_company(self):
        done = self.attach()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Azienda di prova", done.stdout)
        self.assertIn("att-0", done.stdout)
        saved = self.server.attachments[0]
        self.assertEqual((saved["name"], saved["targetCompanyId"]), (self.file.name, COMPANY))
        self.assertEqual(self.server.files["file-0"], self.file.read_bytes())
        self.assertEqual(self.server.upload_vars["s"], self.file.stat().st_size)

    def test_uploads_on_opportunity_with_label(self):
        done = self.attach("--name", "Proposta, versione 2", target=("--opportunity", OPPORTUNITY))
        self.assertEqual(done.returncode, 0, done.stderr)
        saved = self.server.attachments[0]
        self.assertEqual((saved["name"], saved["targetOpportunityId"]), ("Proposta, versione 2", OPPORTUNITY))

    def test_key_is_not_sent_to_signed_urls(self):
        self.attach()
        signed = [c for c in self.server.calls if c[1].startswith(("/upload/", "/file/"))]
        self.assertEqual(len(signed), 2)
        self.assertTrue(all(auth is None for _, _, auth in signed))

    def test_same_name_and_content_is_already_done(self):
        self.server.add(self.file.name, self.file.read_bytes())
        done = self.attach()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("Già caricato", done.stdout)
        self.assertEqual(self.writes(), [])

    def test_same_name_different_content_stops(self):
        self.server.add(self.file.name, b"altro")
        done = self.attach()
        self.assertEqual(done.returncode, 3)
        self.assertIn("att-0", done.stderr)
        self.assertEqual(self.writes(), [])

    def test_duplicate_is_found_beyond_first_page(self):
        self.server.page_size = 2
        for n in range(4):
            self.server.add(f"altro-{n}.md", b"x")
        self.server.add(self.file.name, b"altro")
        self.assertEqual(self.attach().returncode, 3)

    def test_same_name_on_another_target_is_not_a_duplicate(self):
        self.server.add(self.file.name, b"altro", "targetOpportunityId", OPPORTUNITY)
        self.assertEqual(self.attach().returncode, 0)

    def test_hash_mismatch_reports_attachment_id(self):
        self.server.corrupt = True
        done = self.attach()
        self.assertEqual(done.returncode, 4)
        self.assertIn("att-0", done.stderr)
        self.assertIn("sha256", done.stderr)

    def test_any_failure_after_creation_reports_attachment_id(self):
        for odd in ({"data": {"attachment": None}}, {"data": {}}, {"altro": 1}, "cut"):
            with self.subTest(odd=odd):
                self.server.attachments = []
                self.server.odd_reread = odd
                done = self.attach()
                self.assertEqual(done.returncode, 4)
                self.assertIn("att-0", done.stderr)
                self.assertIn("Rilancia", done.stderr)

    def test_invalid_signed_url_does_not_leak_the_token(self):
        self.server.bad_url = True
        self.assertEqual(self.attach().returncode, 4)

    def test_truncated_download_is_not_a_different_content(self):
        self.server.add(self.file.name, self.file.read_bytes())
        self.server.truncate = True
        done = self.attach()
        self.assertEqual(done.returncode, 1)
        self.assertIn("incompleto", done.stderr)
        self.assertEqual(self.writes(), [])

    def test_unverified_upload_is_recognized_on_retry(self):
        self.server.truncate = True
        self.assertEqual(self.attach().returncode, 4)
        self.server.truncate = False
        self.assertEqual(self.attach().returncode, 0)
        self.assertEqual(len(self.server.attachments), 1)

    def test_namesake_without_file_does_not_hide_the_good_one(self):
        self.server.add(self.file.name, b"")["file"] = []
        self.assertEqual(self.attach().returncode, 3)
        self.server.add(self.file.name, self.file.read_bytes())
        self.assertEqual(self.attach().returncode, 0)

    def test_malformed_instance_address(self):
        for url in ("https://[::1", "https://host:abc", "ftp://host"):
            with self.subTest(url=url):
                self.assertEqual(self.attach(url=url).returncode, 1)

    def test_wrong_target_is_not_verified(self):
        self.server.wrong_target = True
        self.assertEqual(self.attach().returncode, 4)

    def test_forbidden_stops_with_role_message(self):
        self.server.deny = ("POST", "/rest/attachments")
        done = self.attach()
        self.assertEqual(done.returncode, 1)
        self.assertIn("403", done.stderr)
        self.assertEqual(self.server.attachments, [])

    def test_redirect_is_not_followed(self):
        self.server.redirect = True
        self.assertEqual(self.attach().returncode, 1)
        self.assertNotIn("/altrove", [c[1] for c in self.server.calls])

    def test_missing_key_says_what_to_configure_and_ignores_admin_variable(self):
        self.key.unlink()
        done = self.attach(env={"TWENTY_API_KEY": KEY})
        self.assertEqual(done.returncode, 1)
        self.assertIn("--key-file", done.stderr)
        self.assertEqual(self.server.calls, [])

    def test_unknown_target_stops_before_upload(self):
        done = self.attach(target=("--company", OPPORTUNITY))
        self.assertEqual(done.returncode, 1)
        self.assertEqual(self.writes(), [])

    def test_empty_or_missing_file(self):
        self.file.write_bytes(b"")
        self.assertEqual(self.attach().returncode, 1)
        self.file.unlink()
        self.assertEqual(self.attach().returncode, 1)
        self.assertEqual(self.server.calls, [])

    def test_bad_arguments(self):
        self.assertEqual(self.attach(target=()).returncode, 2)
        self.assertEqual(self.attach(target=("--company", "abc")).returncode, 2)
        self.assertEqual(self.attach("--opportunity", OPPORTUNITY).returncode, 2)

    def test_plain_http_outside_this_machine_is_refused(self):
        self.assertEqual(self.attach(url="http://example.invalid").returncode, 1)


if __name__ == "__main__":
    unittest.main()
