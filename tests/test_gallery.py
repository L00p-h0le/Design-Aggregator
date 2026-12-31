import json
import subprocess
import sys
import tempfile
import threading
import unittest
from pathlib import Path
from unittest.mock import patch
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

    def fixture(self, slot, attempt=1):
        folder = self.round / slot / str(attempt)
        (folder / "assets").mkdir(parents=True)
        (folder / "index.html").write_text('<img src="assets/icon.png">')
        (folder / "thumb.png").write_bytes(f"{slot}-{attempt}".encode())
        return folder

    def test_matching_thumbnails_follow_displayed_attempts(self):
        for slot in ("A1", "A2", "B3"):
            folder = self.fixture(slot)
            (folder / "assets/icon.png").write_bytes(b"icon")
            (folder / "thumb.png").write_bytes(b"same preview")
            self.assertTrue(gallery.publish(self.round, slot, 1))
        cards = self.manifest()
        self.assertEqual(cards["A1"]["duplicates"], ["A2", "B3"])
        self.assertEqual(cards["B3"]["duplicates"], ["A1", "A2"])
        self.assertNotIn("duplicates", cards["B1"])
        self.assertEqual(gallery.retry(self.round, "A2", "duplicate"), 2)
        self.assertEqual(self.manifest()["A1"]["duplicates"], ["A2", "B3"])
        (self.fixture("A2", 2) / "assets/icon.png").write_bytes(b"new")
        self.assertTrue(gallery.publish(self.round, "A2", 2))
        cards = self.manifest()
        self.assertNotIn("duplicates", cards["A2"])
        self.assertEqual(cards["A1"]["duplicates"], ["B3"])
        self.assertEqual(cards["B3"]["duplicates"], ["A1"])

    def test_clear_visual_flag_keeps_the_preview(self):
        (self.fixture("A2") / "assets/icon.png").write_bytes(b"icon")
        self.assertTrue(gallery.publish(self.round, "A2", 1))
        before = self.manifest()["A2"]
        gallery.request(self.round, "label", "A2", "Similar to C2: mint field and pixel key")
        self.assertIn("mint field", self.manifest()["A2"]["label"])
        gallery.request(self.round, "label", "A2", "-")
        self.assertEqual(self.manifest()["A2"], before)

    def test_resume_saved_round(self):
        folder = self.fixture("A1")
        (folder / "assets/icon.png").write_bytes(b"original")
        self.assertTrue(gallery.publish(self.round, "A1", 1))
        gallery.request(self.round, "save")
        (self.round / "records/A1.json").unlink()
        (self.round / "index.json").write_text("{}")
        (folder / "assets/icon.png").write_bytes(b"late")
        self.server.shutdown()
        self.server.server_close()
        with gallery.make_server(self.round, resume=True) as resumed:
            record = json.loads((self.round / "records/A1.json").read_text())
            self.assertEqual(json.loads((self.round / "index.json").read_text()), {"R1-A1": record})
            thread = threading.Thread(target=resumed.serve_forever)
            thread.start()
            try:
                with urlopen(f"http://127.0.0.1:{resumed.server_port}/A1/1/assets/icon.png") as reply:
                    self.assertEqual(reply.read(), b"original")
                self.assertEqual(gallery.retry(self.round, "A1", "manual"), 2)
            finally:
                resumed.shutdown()
                thread.join()

    def test_failed_saved_publish(self):
        icon = self.fixture("A1") / "assets/icon.png"
        icon.write_bytes(b"icon")
        gallery.request(self.round, "save")
        with patch.object(gallery.preferences, "save", side_effect=OSError("Locked")):
            with self.assertRaises(ValueError):
                gallery.publish(self.round, "A1", 1)
        self.assertEqual(self.manifest()["A1"]["status"], "pending")
        self.assertFalse((self.round / "records/A1.json").exists())
        with self.assertRaises(ValueError):
            gallery.retry(self.round, "B1", "manual")
        self.server.shutdown()
        self.server.server_close()
        with gallery.make_server(self.round, resume=True):
            self.assertFalse((self.round / "records/A1.json").exists())
            self.assertEqual(json.loads((self.round / "index.json").read_text()), {})
            icon.write_bytes(b"replacement")
            self.assertTrue(gallery.publish(self.round, "A1", 1))
            self.assertEqual((self.round / ".published/A1/1/assets/icon.png").read_bytes(), b"replacement")

    def test_failed_saved_freeze(self):
        gallery.request(self.round, "save")
        with patch.object(gallery.preferences, "save", side_effect=OSError("Locked")):
            with self.assertRaises(ValueError):
                gallery.request(self.round, "freeze", queue=True)
        with self.assertRaises(ValueError):
            gallery.freeze(self.round)
        self.assertFalse(json.loads((self.round / ".saved").read_text())["frozen"])

    def test_shortlist(self):
        self.assertEqual(gallery.next_round([]), [(letter, None) for letter in "ABCD"])
        self.assertEqual(gallery.next_round(["C2"]), [("C", "C2")] * 3)
        self.assertEqual(gallery.next_round(["C2", "A1"]), [("C", "C2"), ("A", "A1")])

    def test_earlier_id(self):
        def refine(*sources):
            result = subprocess.run([sys.executable, gallery.__file__, "refine", self.round,
                                     snapshot, *sources, "--queue"], check=True, capture_output=True,
                                    text=True, timeout=10)
            return [json.loads(line) for line in result.stdout.splitlines()]

        snapshot = self.round / "snapshot.json"
        snapshot.write_text("{}")
        for slot in ("C2", "A1", "D3"):
            (self.fixture(slot) / "assets/icon.png").write_bytes(b"original")
            self.assertTrue(gallery.publish(self.round, slot, 1))
        first = self.manifest()["C2"]
        (self.round / "C2/1/assets/icon.png").write_bytes(b"late edit")
        worker, = refine("R1-C2")
        self.assertEqual(worker["skill"], "design-taste-frontend")
        self.assertEqual(len(worker["outputs"]), 3)
        prompt = json.loads(Path(worker["brief"]).read_text(encoding="utf-8"))["prompt"]
        self.assertIn("three distinct variations", prompt)
        self.assertNotIn("Native direction", prompt)
        second = self.round / "R2"
        for path in worker["outputs"]:
            folder = Path(path)
            self.assertEqual(folder.parents[1], second)
            (folder / "index.html").write_text("second")
            (folder / "thumb.png").write_bytes(b"thumb")
            self.assertTrue(gallery.request(second, "publish", folder.parent.name, 1, queue=True))
        self.assertEqual(self.manifest()["C2"], first)
        self.assertEqual(self.manifest()["R2-C2"]["status"], "ready")
        index = json.loads((self.round / "index.json").read_text())
        self.assertEqual(index["R1-C2"], first)
        self.assertEqual(index["R2-C2"], self.manifest()["R2-C2"])
        combined, = refine("R1-C2", "R1-A1", "R1-D3", "--combine")
        self.assertEqual(list(map(Path, combined["outputs"])), [self.round / "R3/R3-C4/1"])
        design = json.loads(Path(combined["brief"]).read_text(encoding="utf-8"))
        self.assertEqual(design["snapshot"]["base"], "R1-C2")
        self.assertEqual(list(design["snapshot"]["sources"]), ["R1-C2", "R1-A1", "R1-D3"])
        self.assertIn("one preview", design["prompt"])
        self.assertEqual(design["snapshot"]["viewports"], [[1440, 900]])
        self.assertEqual(self.manifest()["R3-C4"]["widths"], [1440])
        self.assertEqual((self.round / "R3/sources/R1-C2/assets/icon.png").read_bytes(), b"original")
        self.denied("/R3/sources/R1-C2/index.html")
        with self.assertRaises(ValueError):
            gallery.request(self.round, "refine", ["R2-A1"], {"snapshot": {}})

    def test_refine_write_failure(self):
        folder = self.round / "R2"
        with self.assertRaises(ValueError):
            gallery.request(self.round, "refine", [], {"snapshot": {"bad": float("nan")}})
        self.assertFalse(folder.exists())
        folder.mkdir()
        with self.assertRaises(ValueError):
            gallery.request(self.round, "refine", [], {"snapshot": {}})
        folder.rmdir()
        workers = gallery.request(self.round, "refine", [], {"snapshot": {}})
        self.assertEqual(len(workers), 4)
        plans = [json.loads(Path(w["brief"]).read_text(encoding="utf-8"))["snapshot"]["exploration"]
                 for w in workers]
        self.assertTrue(all(plan == plans[0] for plan in plans))
        self.assertEqual(set(plans[0]), {f"R2-{letter}{i}" for i, letter in enumerate("ABCD", 1)})
        self.assertTrue((folder / "R2-A1.json").is_file())

    def test_failed_index_commit(self):
        record = self.round / "records/A1.json"
        replace = Path.replace

        def fail_index(path, destination):
            if destination.name == "index.json":
                raise OSError("Index locked")
            return replace(path, destination)

        for attempt in (1, 2):
            (self.fixture("A1", attempt) / "assets/icon.png").write_bytes(b"icon")
            previous = self.manifest()["A1"]
            with patch.object(Path, "replace", fail_index):
                self.assertFalse(gallery.publish(self.round, "A1", attempt))
            self.assertEqual(self.manifest()["A1"], previous)
            if attempt == 1:
                self.assertFalse(record.exists())
            else:
                self.assertEqual(json.loads(record.read_text())["attempt"], 1)
                self.assertEqual(json.loads((self.round / "index.json").read_text())["R1-A1"]["attempt"], 1)
            self.assertTrue(gallery.publish(self.round, "A1", attempt))
            self.assertEqual(json.loads(record.read_text()), self.manifest()["A1"])
            if attempt == 1:
                gallery.retry(self.round, "A1", "manual")

    def test_stale_publish(self):
        for slot in ("A1", "B1"):
            (self.fixture(slot) / "assets/icon.png").write_bytes(b"icon")
        self.assertEqual(gallery.retry(self.round, "A1", "repair"), 2)
        self.assertFalse(gallery.publish(self.round, "A1", 1))
        folder = self.fixture("A1", 2)
        (folder / "assets/icon.png").write_bytes(b"winner")
        self.assertTrue(gallery.publish(self.round, "A1", 2))
        gallery.freeze(self.round)
        self.assertFalse(gallery.publish(self.round, "B1", 1))
        self.assertFalse(gallery.publish(self.round, "A1", 2))
        with self.assertRaises(ValueError):
            gallery.retry(self.round, "A1", "manual")
        with urlopen(self.url + "/A1/2/assets/icon.png") as response:
            self.assertEqual(response.read(), b"winner")

    def test_failed_replacement(self):
        (self.fixture("A1") / "assets/icon.png").write_bytes(b"icon")
        self.assertTrue(gallery.publish(self.round, "A1", 1))
        original = self.manifest()["A1"]
        self.assertEqual(gallery.retry(self.round, "A1", "duplicate"), 2)
        self.assertFalse(gallery.publish(self.round, "A1", 2))
        gallery.request(self.round, "failed", "A1", "broken")
        (self.fixture("A1", 2) / "assets/icon.png").write_bytes(b"late")
        self.assertFalse(gallery.publish(self.round, "A1", 2))
        self.assertEqual(self.manifest()["A1"]["preview"], original["preview"])
        self.assertEqual(self.manifest()["A1"]["status"], "ready")
        (self.fixture("A2") / "assets/icon.png").write_bytes(b"icon")
        self.assertTrue(gallery.publish(self.round, "A2", 1))
        with self.assertRaises(ValueError):
            gallery.retry(self.round, "A2", "duplicate")
        self.assertEqual(gallery.retry(self.round, "A1", "repair"), 3)
        (self.fixture("A1", 3) / "assets/icon.png").write_bytes(b"new")
        self.assertTrue(gallery.publish(self.round, "A1", 3))
        gallery.request(self.round, "label", "A1", "Similar to B1")
        self.assertEqual(self.manifest()["A1"]["label"], "Similar to B1")
        self.assertEqual(self.manifest()["A1"]["preview"], "/A1/3/index.html")
        with self.assertRaises(ValueError):
            gallery.retry(self.round, "A1", "repair")

    def test_replacement_labels(self):
        for slot in ("A1", "B1"):
            (self.fixture(slot) / "assets/icon.png").write_bytes(b"icon")
            self.assertTrue(gallery.publish(self.round, slot, 1))
            if slot == "A1":
                gallery.request(self.round, "label", slot, "Similar layout")
            gallery.retry(self.round, slot, "duplicate")
            gallery.request(self.round, "failed", slot, "broken")
            if slot == "B1":
                gallery.request(self.round, "label", slot, "Similar layout")
            entry = self.manifest()[slot]
            self.assertEqual(entry["label"], "Similar layout")
            self.assertEqual(entry["reason"], "failed · broken")

    def test_failed_requires_retry(self):
        gallery.request(self.round, "failed", "A1", "broken")
        with self.assertRaises(ValueError):
            gallery.request(self.round, "pending", "A1", "Started")
        self.assertEqual(self.manifest()["A1"]["status"], "failed")

    def test_queue_cli(self):
        def run(command, *args):
            return subprocess.run([sys.executable, gallery.__file__, command, self.round, *args, "--queue"],
                                  capture_output=True, text=True, timeout=10, check=True)
        run("queued", "B1", "Waiting for capacity")
        self.assertEqual(self.manifest()["B1"]["status"], "queued")
        run("pending", "B1", "Started")
        run("failed", "B1", "Missing skill")
        self.assertEqual(self.manifest()["B1"]["status"], "failed")
        self.assertEqual(run("retry", "B1", "manual").stdout.strip(), "2")
        (self.fixture("B1", 2) / "assets/icon.png").write_bytes(b"icon")
        run("publish", "B1", "2")
        run("freeze")
        self.assertEqual(self.manifest()["B1"]["attempt"], 2)

    def denied(self, path):
        with self.assertRaises(HTTPError) as exc:
            urlopen(self.url + path)
        self.assertEqual(exc.exception.code, 404)

    def test_mobile_is_separate_per_round(self):
        sizes = [[1366, 768], [390, 844]]
        gallery.prepare_brief(self.round, {"viewports": sizes})
        folder = self.fixture("A1")
        (folder / "assets/icon.png").write_bytes(b"icon")
        (folder / "thumb.png").write_bytes(b"thumb")
        self.assertTrue(gallery.publish(self.round, "A1", 1))
        self.assertEqual(self.manifest()["A1"]["widths"], [1366, 390])
        gallery.request(self.round, "refine", ["R1-A1"], {"snapshot": {}})
        self.assertEqual(self.manifest()["R2-A3"]["widths"], [1440])
        worker, = gallery.request(self.round, "refine", ["R1-A1"], {"snapshot": {"viewports": sizes}})
        self.assertEqual(self.manifest()["R3-A3"]["widths"], [1366, 390])
        self.assertEqual(json.loads(Path(worker["brief"]).read_text())["snapshot"]["viewports"], sizes)
        with self.assertRaises(ValueError):
            gallery.preview_sizes({"viewports": []})

    def test_shared_brief(self):
        brief = {"scope": "Pricing", "plans": ["Solo", "Studio"]}
        path = gallery.prepare_brief(self.round, brief)
        self.denied("/brief.json")
        prompt = (gallery.WEB.parents[1] / "references/worker.md").read_text(encoding="utf-8")
        workers = list(gallery.assignments(path))
        self.assertEqual([worker["skill"] for worker in workers], [
            "frontend-design", "ui-ux-pro-max", "design-taste-frontend", "impeccable"
        ])
        plan = json.loads(path.read_text(encoding="utf-8"))["snapshot"]["exploration"]
        self.assertEqual(set(plan), {letter + row for letter in "ABCD" for row in "23"})
        layouts, motions = zip(*(pair.split(" | ") for pair in plan.values()))
        self.assertEqual(len(set(layouts)), 8)
        self.assertEqual(len(set(motions)), 8)
        self.assertEqual(gallery.exploration_plan({"comparison": "strict"}, gallery.SLOTS), {})
        for letter, worker in zip("ABCD", workers):
            common = json.loads(Path(worker["brief"]).read_text(encoding="utf-8"))
            self.assertEqual(common, {"snapshot": dict(brief, exploration=plan, viewports=[[1440, 900]]),
                                      "prompt": prompt})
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
