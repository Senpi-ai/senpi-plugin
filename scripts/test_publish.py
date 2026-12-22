#!/usr/bin/env python3
"""Tests for publish.yml's prod guard: python3 -m unittest discover -s scripts -p 'test_*.py'

The guard's own shell text is taken from the workflow and run against a local
repository that stands in for GitHub."""
import os, pathlib, subprocess, tempfile, unittest
import yaml

WORKFLOW = pathlib.Path(__file__).resolve().parent.parent / ".github" / "workflows" / "publish.yml"
STEP = "Prod publishes package release"


def git(cwd, *args):
    done = subprocess.run(
        ["git", "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
        cwd=cwd, check=True, capture_output=True, text=True)
    return done.stdout.strip()


class ProdPublishPackagesRelease(unittest.TestCase):
    def setUp(self):
        self.steps = yaml.safe_load(WORKFLOW.read_text())["jobs"]["publish"]["steps"]
        self.names = [s.get("name", "") for s in self.steps]
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = pathlib.Path(tmp.name)
        self.origin = self.work / "origin"
        self.origin.mkdir()
        git(self.origin, "init", "-q", "-b", "release")
        git(self.origin, "commit", "-q", "--allow-empty", "-m", "one")
        git(self.origin, "commit", "-q", "--allow-empty", "-m", "two")
        git(self.origin, "tag", "-a", "v2", "-m", "v2")
        git(self.origin, "checkout", "-q", "-b", "my-branch")
        git(self.origin, "commit", "-q", "--allow-empty", "-m", "unreviewed")
        git(self.origin, "checkout", "-q", "release")

    def guard(self, source, before=lambda: None):
        """The guard's exit code and output with `source` checked out in src/."""
        git(self.work, "clone", "-q", str(self.origin), "src")
        git(self.work / "src", "checkout", "-q", source)
        before()
        run = self.steps[self.names.index(STEP)]["run"]
        env = {**os.environ, "SOURCE": source, "TOKEN": "t"}
        done = subprocess.run(["bash", "-e", "-c", run], cwd=self.work, env=env, capture_output=True, text=True)
        return done.returncode, done.stdout + done.stderr

    def test_release_passes(self):
        self.assertEqual(self.guard("release")[0], 0)

    def test_a_tag_on_releases_head_passes(self):
        self.assertEqual(self.guard("v2")[0], 0)

    def test_another_branch_is_refused(self):
        code, out = self.guard("my-branch")
        self.assertNotEqual(code, 0)
        self.assertIn("::error::", out)

    def test_an_older_release_commit_is_refused(self):
        self.assertNotEqual(self.guard("release~1")[0], 0)

    def test_refused_when_release_moved_on(self):
        moved = lambda: git(self.origin, "commit", "-q", "--allow-empty", "-m", "three")
        self.assertNotEqual(self.guard("release", moved)[0], 0)

    def test_refused_when_releases_head_cannot_be_read(self):
        gone = lambda: git(self.origin, "branch", "-m", "release", "renamed")
        code, out = self.guard("release", gone)
        self.assertNotEqual(code, 0)
        self.assertIn("::error::", out)
        self.origin.rename(self.work / "away")
        run = self.steps[self.names.index(STEP)]["run"]
        done = subprocess.run(["bash", "-e", "-c", run], cwd=self.work, capture_output=True,
                              env={**os.environ, "SOURCE": "release", "TOKEN": "t"})
        self.assertNotEqual(done.returncode, 0)

    def test_runs_for_prod_publishes_before_anything_is_built_or_pushed(self):
        at = self.names.index(STEP)
        self.assertTrue(self.names[at - 1].startswith("Plugin ("), "right after the source checkout")
        self.assertLess(at, next(i for i, n in enumerate(self.names) if n.startswith("Stage")))
        self.assertLess(at, next(i for i, n in enumerate(self.names) if n.startswith("Push to")))
        self.assertEqual(self.steps[at]["if"], "github.event_name == 'workflow_dispatch' && env.ENVIRONMENT == 'prod' && env.PUBLISH == 'true'")


if __name__ == "__main__":
    unittest.main()
