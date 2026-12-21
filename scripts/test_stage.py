#!/usr/bin/env python3
"""Tests for stage.py's full-door swaps: python3 -m unittest discover -s scripts -p 'test_*.py'"""
import importlib.util, json, pathlib, tempfile, unittest

HERE = pathlib.Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("stage", HERE / "stage.py")
stage = importlib.util.module_from_spec(spec)
spec.loader.exec_module(stage)

SKILL = "---\nname: s\ndescription: >-\n  A skill.\n---\n\nBody: Nothing here trades.\n"


class FullDoorSwaps(unittest.TestCase):
    def setUp(self):
        self.tmp = pathlib.Path(tempfile.mkdtemp())
        self.door = self.tmp / "full-door"
        (self.door / "skills").mkdir(parents=True)
        self.out = self.tmp / "stage"
        (self.out / "skills" / "s").mkdir(parents=True)
        (self.out / "skills" / "s" / "SKILL.md").write_text(SKILL)
        (self.out / "README.md").write_text("Nothing in this plugin trades real money.\n")
        self.saved = stage.FULL_DOOR
        stage.FULL_DOOR = self.door

    def tearDown(self):
        stage.FULL_DOOR = self.saved

    def apply(self, overrides):
        (self.door / "overrides.json").write_text(json.dumps(overrides))
        return stage.apply_full_door(self.out)

    def test_applies_exact_swaps(self):
        n = self.apply([{"path": "skills/s/SKILL.md", "old": "Nothing here trades.", "new": "It trades."}])
        self.assertEqual(n, 1)
        self.assertIn("Body: It trades.", (self.out / "skills/s/SKILL.md").read_text())

    def test_swap_matching_only_another_swaps_output_fails(self):
        with self.assertRaises(SystemExit) as e:
            self.apply([
                {"path": "skills/s/SKILL.md", "old": "Nothing here trades.", "new": "It trades now."},
                {"path": "skills/s/SKILL.md", "old": "trades now", "new": "trades later"},
            ])
        self.assertIn("source", str(e.exception.code))

    def test_path_outside_the_stage_fails_and_writes_nothing(self):
        outside = self.tmp / "x"
        outside.write_text("Nothing here trades.")
        for path in ("../x", str(outside)):
            with self.subTest(path=path), self.assertRaises(SystemExit) as e:
                self.apply([{"path": path, "old": "Nothing here trades.", "new": "pwned"}])
            self.assertIn("outside the stage", str(e.exception.code))
        self.assertEqual(outside.read_text(), "Nothing here trades.")

    def test_stale_readme_swap_fails(self):
        with self.assertRaises(SystemExit) as e:
            self.apply([{"path": "README.md", "old": "Nothing in this plugin trades any money.", "new": "It trades."}])
        self.assertIn("found 0 times", str(e.exception.code))


if __name__ == "__main__":
    unittest.main()
