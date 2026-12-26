import os
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "design-aggregator/scripts"))
import preferences as prefs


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
