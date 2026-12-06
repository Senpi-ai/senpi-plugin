#!/usr/bin/env python3
"""Stage an installable copy of the plugin for one environment.

Copies the plugin (no workflows, no scripts) from --source to --out, points it
at that environment's server, and regenerates every host manifest from the
staged plugin.json and mcp.json with build-manifests.py. The result is the
tree the publish workflow pushes to the dist/<environment> branch, the one an
agent installs from.

  prod  the source as it is, with fresh manifests
  dev   the dev connector, and the version becomes <version>-dev.<build>, so
        each publish is a new version for an agent that updates plugins by it

What is staged is the full package, the one people install from the setup
prompt. Its server address carries ?toolset=full, so the connector can tell
those installs from the directory package (the source as the app directories
list it). The skills are the source's own.

Usage: python3 scripts/stage.py --env dev|prod --source DIR --out DIR [--build N]
"""
import argparse, json, pathlib, shutil, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
SERVERS = {
    "prod": "https://mcp.senpi.ai/mcp",
    "dev": "https://senpi-agent-bridge.dev.senpi.ai/connector/mcp",
}
# What an install needs. Everything else in the source (.github, scripts) stays out.
FILES = ["plugin.json", "mcp.json", "README.md", "LICENSE", ".gitignore"]
FOLDERS = ["skills", "assets"]
# The full package's mark on its server address (see the module text).
TOOLSET = "?toolset=full"
GENERATED = [
    ".mcp.json", ".claude-plugin/plugin.json", ".claude-plugin/marketplace.json",
    ".codex-plugin/plugin.json", ".cursor-plugin/plugin.json", ".grok-plugin/plugin.json",
    ".agents/plugins/marketplace.json",
]
SKIP = shutil.ignore_patterns(".DS_Store", "Thumbs.db", "desktop.ini", "__MACOSX")


def dump(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def build_manifests(out):
    """Regenerate every host manifest in the stage from its plugin.json and mcp.json."""
    # build-manifests.py writes beside its own parent folder, so run a copy from the stage.
    tools = out / "scripts"
    tools.mkdir()
    shutil.copy2(HERE / "build-manifests.py", tools / "build-manifests.py")
    try:
        subprocess.run([sys.executable, str(tools / "build-manifests.py")], check=True, stdout=subprocess.DEVNULL)
    finally:
        shutil.rmtree(tools)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--env", choices=sorted(SERVERS), required=True)
    ap.add_argument("--source", required=True, type=pathlib.Path)
    ap.add_argument("--out", required=True, type=pathlib.Path)
    ap.add_argument("--build", default="0", help="build number for the dev version")
    a = ap.parse_args()
    if not a.build.isdigit():
        sys.exit("--build must be a number")
    src, out = a.source.resolve(), a.out.resolve()
    if out.exists() and any(out.iterdir()):
        sys.exit(f"{out} is not empty")
    out.mkdir(parents=True, exist_ok=True)

    for name in FILES:
        if not (src / name).is_file():
            if name == ".gitignore":
                continue
            sys.exit(f"{src} has no {name}: not a plugin source")
        shutil.copy2(src / name, out / name)
    for name in FOLDERS:
        shutil.copytree(src / name, out / name, ignore=SKIP)

    # The source's own manifests, to say below whether it had let any go stale.
    before = {g: (src / g).read_text() if (src / g).is_file() else None for g in GENERATED}
    # Fresh manifests for the source as it is, before anything here changes it:
    # the toolset address below would otherwise make every source look stale.
    build_manifests(out)
    stale = [g for g in GENERATED if before[g] != (out / g).read_text()]

    plugin = json.loads((out / "plugin.json").read_text())
    mcp = json.loads((out / "mcp.json").read_text())
    if a.env == "dev":
        plugin["version"] = f"{plugin['version']}-dev.{a.build}"
        dump(out / "plugin.json", plugin)
    url = SERVERS[a.env] + TOOLSET
    for server in mcp["mcpServers"].values():
        server["url"] = url
    dump(out / "mcp.json", mcp)
    build_manifests(out)

    if a.env == "prod" and stale:
        print(f"::warning::the source's manifests were stale and are regenerated here: {', '.join(stale)}")
    leftovers = sorted(p.relative_to(out).as_posix() for p in out.rglob("*")
                       if p.suffix == ".py" or ".github" in p.parts)
    if leftovers:
        sys.exit(f"staged files that must not ship: {leftovers}")
    skills = sorted(p.parent.name for p in (out / "skills").glob("*/SKILL.md"))
    print(f"{out}: {plugin['name']} {plugin['version']}, {len(skills)} skills, server {url}")


if __name__ == "__main__":
    main()
