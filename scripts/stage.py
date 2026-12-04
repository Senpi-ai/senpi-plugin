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
prompt. It differs from the directory package (the source as the app
directories list it) in two ways:

  - its server address carries ?toolset=full, so the connector knows the
    install and tells it the latest plugin version
  - it carries the skills under full/skills (senpi-update), each stamped with
    the staged version, the plugin's name and the environment's setup guide

Usage: python3 scripts/stage.py --env dev|prod --source DIR --out DIR [--build N]
"""
import argparse, json, pathlib, re, shutil, subprocess, sys

HERE = pathlib.Path(__file__).resolve().parent
SERVERS = {
    "prod": "https://mcp.senpi.ai/mcp",
    "dev": "https://senpi-agent-bridge.dev.senpi.ai/connector/mcp",
}
# What an install needs. Everything else in the source (.github, scripts) stays out.
FILES = ["plugin.json", "mcp.json", "README.md", "LICENSE", ".gitignore"]
FOLDERS = ["skills", "assets"]
# The full package's own address and skills (see the module text).
TOOLSET = "?toolset=full"
FULL_SKILLS = HERE.parent / "full" / "skills"
GUIDES = {
    "prod": "https://senpi.ai/agents.md",
    "dev": "https://dev.senpi.ai/agents.md",
}
PLACEHOLDER = re.compile(r"\{\{([A-Z]+)\}\}")
GENERATED = [
    ".mcp.json", ".claude-plugin/plugin.json", ".claude-plugin/marketplace.json",
    ".codex-plugin/plugin.json", ".cursor-plugin/plugin.json", ".grok-plugin/plugin.json",
    ".agents/plugins/marketplace.json",
]
SKIP = shutil.ignore_patterns(".DS_Store", "Thumbs.db", "desktop.ini", "__MACOSX")


def dump(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def add_full_skills(out, values):
    """Copy full/skills into the stage, filling {{NAME}} style placeholders."""
    added = []
    for skill in sorted(p for p in FULL_SKILLS.iterdir() if (p / "SKILL.md").is_file()):
        dest = out / "skills" / skill.name
        if dest.exists():
            sys.exit(f"the source already has a skill named {skill.name}")
        shutil.copytree(skill, dest, ignore=SKIP)
        for path in sorted(p for p in dest.rglob("*.md")):
            text = path.read_text()
            unknown = sorted(set(PLACEHOLDER.findall(text)) - set(values))
            if unknown:
                sys.exit(f"{path.relative_to(out)} has placeholders with no value: {unknown}")
            path.write_text(PLACEHOLDER.sub(lambda m: values[m.group(1)], text))
        added.append(skill.name)
    return added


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

    plugin = json.loads((out / "plugin.json").read_text())
    mcp = json.loads((out / "mcp.json").read_text())
    if a.env == "dev":
        plugin["version"] = f"{plugin['version']}-dev.{a.build}"
        dump(out / "plugin.json", plugin)
    url = SERVERS[a.env] + TOOLSET
    for server in mcp["mcpServers"].values():
        server["url"] = url
    dump(out / "mcp.json", mcp)
    added = add_full_skills(out, {"VERSION": plugin["version"], "NAME": plugin["name"], "GUIDE": GUIDES[a.env]})

    # build-manifests.py writes beside its own parent folder, so run a copy from the stage.
    tools = out / "scripts"
    tools.mkdir()
    shutil.copy2(HERE / "build-manifests.py", tools / "build-manifests.py")
    try:
        subprocess.run([sys.executable, str(tools / "build-manifests.py")], check=True, stdout=subprocess.DEVNULL)
    finally:
        shutil.rmtree(tools)

    if a.env == "prod":
        stale = [g for g in GENERATED if before[g] != (out / g).read_text()]
        if stale:
            print(f"::warning::the source's manifests were stale and are regenerated here: {', '.join(stale)}")
    leftovers = sorted(p.relative_to(out).as_posix() for p in out.rglob("*")
                       if p.suffix == ".py" or ".github" in p.parts)
    if leftovers:
        sys.exit(f"staged files that must not ship: {leftovers}")
    skills = sorted(p.parent.name for p in (out / "skills").glob("*/SKILL.md"))
    print(f"{out}: {plugin['name']} {plugin['version']}, {len(skills)} skills "
          f"({', '.join(added)} added for the full package), server {url}")


if __name__ == "__main__":
    main()
