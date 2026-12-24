#!/usr/bin/env python3
"""Tests for stage.py: python3 -m unittest discover -s scripts -p 'test_*.py'"""
import importlib.util, json, pathlib, subprocess, sys, tempfile, unittest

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
        (self.door / "edition.json").write_text(json.dumps({
            "name": "p", "displayName": "P", "marketplace": "m",
            "servers": {"prod": "https://mcp.example/pro", "dev": "https://dev.example/connector/pro"},
            "branches": {"prod": "dist/p", "dev": "dist/p-dev"}}))
        self.out = self.tmp / "stage"
        (self.out / "skills" / "s").mkdir(parents=True)
        (self.out / "skills" / "s" / "SKILL.md").write_text(SKILL)
        (self.out / "README.md").write_text("Nothing in this plugin trades real money.\n")
        self.saved = stage.FULL_DOOR
        stage.FULL_DOOR = self.door

    def tearDown(self):
        stage.FULL_DOOR = self.saved

    def apply(self, overrides, env="prod"):
        (self.door / "overrides.json").write_text(json.dumps(overrides))
        return stage.apply_full_door(self.out, env)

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

    def test_fills_each_environments_server_and_branch(self):
        new = "{{server}} {{branch}} {{discovery}} {{readonly_server}}"
        self.apply([{"path": "README.md", "old": "Nothing in this plugin trades real money.", "new": new}], env="dev")
        self.assertEqual((self.out / "README.md").read_text(),
                         "https://dev.example/connector/pro dist/p-dev /.well-known/oauth-protected-resource/connector/pro "
                         f"{stage.SERVERS['dev']}\n")

    def test_unknown_placeholder_fails(self):
        with self.assertRaises(SystemExit) as e:
            self.apply([{"path": "README.md", "old": "Nothing in this plugin trades real money.", "new": "{{nope}}"}])
        self.assertIn("unknown placeholder", str(e.exception.code))

    def test_stale_readme_swap_fails(self):
        with self.assertRaises(SystemExit) as e:
            self.apply([{"path": "README.md", "old": "Nothing in this plugin trades any money.", "new": "It trades."}])
        self.assertIn("found 0 times", str(e.exception.code))


class Editions(unittest.TestCase):
    """Stage this checkout as each edition, for each environment."""

    @classmethod
    def setUpClass(cls):
        cls.tmp = pathlib.Path(tempfile.mkdtemp())
        cls.stages = {}
        for edition in ("default", "pro"):
            for env in ("dev", "prod"):
                out = cls.tmp / f"{edition}-{env}"
                subprocess.run([sys.executable, str(HERE / "stage.py"), "--edition", edition, "--env", env,
                                "--source", str(HERE.parent), "--out", str(out), "--build", "7"],
                               check=True, stdout=subprocess.DEVNULL)
                cls.stages[edition, env] = out

    def skills(self, edition, env):
        return sorted(p.parent.name for p in (self.stages[edition, env] / "skills").glob("*/SKILL.md"))

    @staticmethod
    def source_skills(root):
        return {p.parent.name for p in (root / "skills").glob("*/SKILL.md")}

    def read(self, edition, env, path):
        return json.loads((self.stages[edition, env] / path).read_text())

    def url(self, edition, env):
        return self.read(edition, env, ".mcp.json")["mcpServers"]["senpi-agent"]["url"]

    def test_default_is_the_source_on_the_plain_default_door(self):
        self.assertEqual(self.url("default", "prod"), "https://mcp.senpi.ai/mcp")
        self.assertEqual(self.url("default", "dev"), "https://senpi-agent-bridge.dev.senpi.ai/connector/mcp")
        for env in ("dev", "prod"):
            out = self.stages["default", env]
            self.assertEqual(self.read("default", env, "plugin.json")["name"], "senpi-agent")
            self.assertEqual(self.read("default", env, ".claude-plugin/marketplace.json")["name"], "senpi")
            self.assertFalse((out / "skills" / "senpi-trade").exists())
            self.assertEqual(self.skills("default", env), sorted(self.source_skills(HERE.parent)))
            for f in ("README.md", "skills/senpi-portfolio/SKILL.md", "skills/senpi-simulations/SKILL.md"):
                self.assertEqual((out / f).read_text(), (HERE.parent / f).read_text(), f)
        self.assertEqual((self.stages["default", "prod"] / "plugin.json").read_text(), (HERE.parent / "plugin.json").read_text())
        self.assertEqual(self.read("default", "dev", "plugin.json")["version"].split("-dev.")[1], "7")

    def test_pro_is_its_own_plugin_on_the_pro_door(self):
        edition = json.loads((HERE.parent / "full-door" / "edition.json").read_text())
        self.assertEqual(self.url("pro", "prod"), "https://mcp.senpi.ai/pro")
        self.assertEqual(self.url("pro", "dev"), "https://senpi-agent-bridge.dev.senpi.ai/connector/pro")
        for env in ("dev", "prod"):
            out = self.stages["pro", env]
            plugin = self.read("pro", env, "plugin.json")
            self.assertEqual(plugin["name"], "senpi-pro")
            self.assertEqual(plugin["extensions"]["com.openai"]["interface"]["displayName"], edition["displayName"])
            for m in (".claude-plugin/marketplace.json", ".agents/plugins/marketplace.json"):
                self.assertEqual(self.read("pro", env, m)["name"], "senpi-pro")
                self.assertEqual(self.read("pro", env, m)["plugins"][0]["name"], "senpi-pro")
            self.assertEqual(self.read("pro", env, ".claude-plugin/plugin.json")["displayName"], edition["displayName"])
            self.assertTrue((out / "README.md").read_text().startswith(f"# {edition['displayName']}\n"))
            # Every source skill plus the Pro-only ones, whatever their number.
            expected = sorted(self.source_skills(HERE.parent) | self.source_skills(HERE.parent / "full-door"))
            self.assertEqual(self.skills("pro", env), expected)
            self.assertIn("senpi-trade", expected)
            for f in out.rglob("*"):
                if f.is_file() and f.suffix in (".md", ".json"):
                    self.assertNotIn("trades real money, moves funds", f.read_text(), f)
            trade = (out / "skills/senpi-trade/SKILL.md").read_text()
            self.assertIn("If the quote tool isn't listed in this connection, trading isn't available here: send the user to the Senpi app.", trade)
            self.assertIn("confirm box", trade)

    def test_pro_readme_names_its_own_environment(self):
        edition = json.loads((HERE.parent / "full-door" / "edition.json").read_text())
        dev = (self.stages["pro", "dev"] / "README.md").read_text()
        self.assertNotIn("mcp.senpi.ai", dev)
        # The auth service starts the Trading box ticked on Pro.
        self.assertIn("**Trading** starts ticked", dev)
        self.assertNotIn("never ticked", dev)
        self.assertNotIn("#dist/pro\"", dev)
        self.assertIn('"Senpi-ai/senpi-plugin#dist/pro-dev"', dev)
        self.assertIn(edition["servers"]["dev"], dev)
        self.assertIn("/.well-known/oauth-protected-resource/connector/pro", dev)
        self.assertIn(stage.SERVERS["dev"], dev)
        prod = (self.stages["pro", "prod"] / "README.md").read_text()
        self.assertNotIn("senpi-agent-bridge.dev", prod)
        self.assertNotIn("dist/pro-dev\"", prod)
        self.assertIn('"Senpi-ai/senpi-plugin#dist/pro"', prod)
        self.assertIn("https://mcp.senpi.ai/pro", prod)
        self.assertIn("/.well-known/oauth-protected-resource/pro", prod)
        for text in (dev, prod):
            self.assertIn("AI-app trading is paused", text)
            self.assertNotIn("{{", text)

    def test_unknown_edition_fails(self):
        r = subprocess.run([sys.executable, str(HERE / "stage.py"), "--edition", "gold", "--env", "dev",
                            "--source", str(HERE.parent), "--out", str(self.tmp / "gold")], capture_output=True)
        self.assertNotEqual(r.returncode, 0)


if __name__ == "__main__":
    unittest.main()
