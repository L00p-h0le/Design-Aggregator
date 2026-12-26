import json
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import urlopen

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "design-aggregator/scripts"))
import gallery


class GalleryTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.round = gallery.create_round(Path(temp.name))
        self.server = gallery.make_server(self.round)
        self.addCleanup(self.server.server_close)
        thread = threading.Thread(target=self.server.serve_forever)
        thread.start()
        self.addCleanup(thread.join)
        self.addCleanup(self.server.shutdown)
        self.url = f"http://127.0.0.1:{self.server.server_port}"

    def manifest(self):
        with urlopen(self.url + "/manifest.json") as response:
            self.assertEqual(response.headers["Cache-Control"], "no-store")
            return {entry["slot"]: entry for entry in json.load(response)}

    def fixture(self, slot):
        folder = self.round / slot / "1"
        (folder / "assets").mkdir(parents=True)
        (folder / "index.html").write_text('<img src="assets/icon.png">')
        (folder / "thumb.png").write_bytes(b"thumbnail")
        return folder

    def denied(self, path):
        with self.assertRaises(HTTPError) as exc:
            urlopen(self.url + path)
        self.assertEqual(exc.exception.code, 404)

    def test_shared_brief(self):
        brief = {"scope": "Pricing", "plans": ["Solo", "Studio"]}
        path = gallery.prepare_brief(self.round, brief)
        self.denied("/brief.json")
        prompt = (gallery.WEB.parents[1] / "references/worker.md").read_text(encoding="utf-8")
        workers = list(gallery.assignments(path))
        self.assertEqual([worker["skill"] for worker in workers], [
            "frontend-design", "ui-ux-pro-max", "design-taste-frontend", "impeccable"
        ])
        for letter, worker in zip("ABCD", workers):
            common = json.loads(Path(worker["brief"]).read_text(encoding="utf-8"))
            self.assertEqual(common, {"snapshot": brief, "prompt": prompt})
            self.assertEqual(worker["outputs"], [str(self.round / f"{letter}{n}" / "1") for n in range(1, 4)])
        with self.assertRaises(FileExistsError):
            gallery.prepare_brief(self.round, {"scope": "changed"})

    def test_partial_round(self):
        slots = self.manifest()
        self.assertEqual(len(slots), 12)
        self.assertTrue(all(item["status"] == "pending" for item in slots.values()))
        for slot in ["A1", "C1"]:
            folder = self.fixture(slot)
            self.denied(f"/{slot}/1/index.html")
            (folder / "assets/icon.png").write_bytes(b"icon")
            self.assertTrue(gallery.publish(self.round, slot, 1))
            self.assertEqual(self.manifest()[slot]["status"], "ready")
        slots = self.manifest()
        self.assertEqual(sum(item["status"] == "pending" for item in slots.values()), 10)
        with urlopen(self.url + slots["A1"]["preview"]) as response:
            policy = response.headers["Content-Security-Policy"]
            self.assertIn("sandbox allow-scripts;", policy)
            document = response.read()
            nonce = document.split(b'nonce="')[1].split(b'"')[0].decode()
            self.assertIn(f"script-src 'nonce-{nonce}';", policy)
            self.assertIn(b"icon.png", document)
        with urlopen(self.url + slots["A1"]["preview"]) as response:
            self.assertNotIn(nonce, response.headers["Content-Security-Policy"])
        with urlopen(self.url + "/A1/1/assets/icon.png") as response:
            self.assertEqual(response.read(), b"icon")

    def test_current_page(self):
        folder = self.fixture("current")
        (folder / "assets/icon.png").write_bytes(b"icon")
        with gallery.make_server(self.round) as server:
            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            try:
                with urlopen(f"http://127.0.0.1:{server.server_port}/manifest.json") as response:
                    entries = json.load(response)
                self.assertEqual(len(entries), 13)
                self.assertEqual(entries[-1]["slot"], "current")
            finally:
                server.shutdown()
                thread.join()
        record = json.loads((self.round / "records/current.json").read_text())
        self.assertEqual(record["preview"], "/current/1/index.html")

    def test_preview_navigation(self):
        folder = self.fixture("A1")
        for markup in ('<a href="https://example.org/">go</a>',
                       '<meta http-equiv="refresh" content="0;url=https://example.org/">',
                       '<form action="/"><button>send</button></form>',
                       '<svg><a xlink:href="//example.org/">go</a></svg>'):
            with self.subTest(markup=markup):
                (folder / "index.html").write_text(markup)
                self.assertFalse(gallery.publish(self.round, "A1", 1))
        (folder / "index.html").write_text('<a href="#plan">Plan</a><input type="checkbox" id="plan">')
        self.assertTrue(gallery.publish(self.round, "A1", 1))

    def test_srcset(self):
        folder = self.fixture("A1")
        (folder / "index.html").write_text('<img srcset="assets/icon.png 1x, assets/large.png 2x">')
        (folder / "assets/icon.png").write_bytes(b"icon")
        self.assertFalse(gallery.publish(self.round, "A1", 1))
        (folder / "assets/large.png").write_bytes(b"large")
        for attribute in ("srcset", "imagesrcset"):
            (folder / "index.html").write_text(f'<img {attribute}="assets/icon.png,thumb.png 1x">')
            self.assertFalse(gallery.publish(self.round, "A1", 1))
        (folder / "index.html").write_text('<img srcset="assets/icon.png, assets/large.png 2x">')
        self.assertTrue(gallery.publish(self.round, "A1", 1))

    def test_private_paths(self):
        folder = self.fixture("A1")
        brief = self.round / "brief.md"
        brief.write_text("private")
        self.assertFalse(gallery.publish(self.round, "A1", 1))
        icon = folder / "assets/icon.png"
        icon.write_bytes(b"icon")
        self.assertTrue(gallery.publish(self.round, "A1", 1))
        icon.write_bytes(b"late edit")
        with urlopen(self.url + "/A1/1/assets/icon.png") as response:
            self.assertEqual(response.read(), b"icon")
        for path in ["/brief.md", "/A1/1/%2e%2e/brief.md", "/control.json", "/A1/1/assets/missing.png"]:
            self.denied(path)

    def test_linked_asset(self):
        folder = self.fixture("A1")
        outside = self.round.parent / "outside.png"
        outside.write_bytes(b"private")
        try:
            (folder / "assets/icon.png").hardlink_to(outside)
        except PermissionError:
            self.skipTest("Hardlink creation denied by filesystem")
        self.assertFalse(gallery.publish(self.round, "A1", 1))
