import json
import os
import threading
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "design-aggregator/scripts"))
import preferences as prefs
import gallery


class Preferences(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name) / "project"
        self.project.mkdir()
        env = patch.dict(os.environ, DESIGN_AGGREGATOR_HOME=str(self.project.parent / "private"))
        env.start()
        self.addCleanup(env.stop)
        self.addCleanup(self.release_rounds)

    def release_rounds(self):
        for folder in list(prefs.leases):
            if folder.parent == prefs.home():
                prefs.release(folder)

    def test_three_distinct_rounds(self):
        for number in (1, 1, 2):
            prefs.record("project", self.project, str(number), "list", {
                "selected": {"layout": "grid", "motion": "fade"},
                "alternatives": {"layout": ["grid", "rows"], "motion": ["fade"]},
                "pins": {"palette": "red"}, "rejected": {"navigation": "rail"}})
        self.assertEqual(prefs.recall(self.project, "list")["defaults"], {})
        prefs.record("project", self.project, "3", "list", {
            "selected": {"layout": "grid"}, "alternatives": {"layout": ["rows"]}})
        self.assertEqual(prefs.recall(self.project / ".", "list")["defaults"], {"layout": "grid"})
        self.assertEqual(prefs.recall(self.project, "detail")["defaults"], {})
        self.assertEqual(len(prefs.inspect(self.project)["project"]["list"]), 3)

    def test_unopposed_correction_retracts_vote(self):
        for number in ("1", "2", "3"):
            prefs.record("project", self.project, number, "list", {
                "selected": {"layout": "grid"}, "alternatives": {"layout": ["rows"]}})
        self.assertEqual(prefs.recall(self.project, "list")["defaults"], {"layout": "grid"})
        prefs.record("project", self.project, "3", "list", {
            "selected": {"layout": "grid"}, "alternatives": {"layout": ["grid"]}})
        self.assertEqual(prefs.recall(self.project, "list")["defaults"], {})

    def test_feedback_and_selection(self):
        for number in range(3):
            prefs.record("project", self.project, str(number), "list", {
                "selected": {"motion": "fade"}, "alternatives": {"motion": ["bounce"]},
                "dislikes": {"motion": "bounce"}})
        result = prefs.recall(self.project, "list")
        self.assertEqual(result["defaults"], {"motion": "fade"})
        self.assertEqual(result["dislikes"], {"motion": "bounce"})

    def test_escaped_cache(self):
        folder = prefs.start()
        prefs.associate(folder, self.project)
        trait = 'caf\u00e9\n12" headings\\bold'
        prompt = folder / "snapshot.json"
        prompt.write_text(json.dumps({"feedback": [{"type": trait}]}))
        prefs.forget(self.project, trait)
        self.assertFalse(prompt.exists())

    def test_switch_to_one_time(self):
        folder = gallery.initialize_round(prefs.start())
        with gallery.make_server(folder) as server:
            thread = threading.Thread(target=server.serve_forever)
            thread.start()
            try:
                gallery.request(folder, "save")
                gallery.request(folder, "one-time")
                gallery.request(folder, "refine", [], {"snapshot": {}, "combine": False})
                self.assertTrue((folder / "R2").exists())
                self.assertFalse((folder / ".saved").exists())
            finally:
                server.shutdown()
                thread.join()
        prefs.release(folder)
        prefs.start()
        self.assertFalse(folder.exists())

    def test_project_over_global(self):
        prefs.record("global", self.project, "1", "list", {"likes": {"layout": "grid"}})
        prefs.record("project", self.project, "2", "list", {"likes": {"layout": "rows"}})
        self.assertEqual(prefs.recall(self.project, "list")["likes"]["layout"], "rows")
        self.assertEqual(prefs.recall(self.project.parent / "other", "list")["likes"]["layout"], "grid")
        self.assertFalse(list(self.project.iterdir()))

    def test_forget(self):
        prefs.record("global", self.project, "1", "list", {"dislikes": {"motion": "bounce"}})
        folder = prefs.start()
        prefs.associate(folder, self.project)
        (folder / "brief.json").write_text("bounce")
        (folder / "run.json").write_text("metadata")
        (folder / "other.json").write_text("unrelated")
        prefs.forget(self.project, "bounce")
        self.assertFalse((folder / "brief.json").exists())
        self.assertTrue((folder / "run.json").exists())
        self.assertTrue((folder / "other.json").exists())
        self.assertEqual(prefs.recall(self.project, "list")["dislikes"], {})

    def test_local_forget_preserves_other_project_prompts(self):
        other = self.project.parent / "other"
        prefs.record("project", self.project, "1", "list", {"likes": {"palette": "green"}})
        folder = prefs.start()
        prefs.associate(folder, other)
        (folder / "brief.json").write_text("green")
        prefs.forget(self.project, "green")
        self.assertTrue((folder / "brief.json").exists())

    def test_one_time_crash(self):
        live = prefs.start()
        dead = prefs.start()
        prefs.record("one-time", self.project, dead.name, "list", {"likes": {"layout": "grid"}})
        prefs.release(dead)
        unrelated = live.parent / "round-other"
        unrelated.mkdir()
        fresh = prefs.start()
        self.assertTrue(fresh.exists())
        self.assertTrue(live.exists())
        self.assertTrue(unrelated.exists())
        self.assertFalse(dead.exists())
        self.assertEqual(prefs.recall(self.project, "list")["likes"], {})
        with self.assertRaises(ValueError):
            prefs.cleanup(live)
        with self.assertRaises(ValueError):
            prefs.cleanup(unrelated)
        prefs.release(live)
        prefs.cleanup(live)
        self.assertFalse(live.exists())
