#!/usr/bin/env python3
"""Build the plugin archive from this repository.

Default layout, "codex": the one archive that installs in both Claude and
ChatGPT, with these at the archive root (OpenAI's "Create draft from ZIP"
looks for .codex-plugin/plugin.json there and refuses one inside a folder):

  .claude-plugin/plugin.json   Claude's manifest
  .codex-plugin/plugin.json    OpenAI's manifest (mcpServers -> ./.mcp.json),
                               with the review cases under extensions["com.openai"]
  .mcp.json                    the server, shared by both
  skills/ assets/ README.md LICENSE

.mcp.json keeps Claude's transport spelling ("http", which OpenAI's plugin docs
use too) and adds OpenAI's sign-in hint, openai_server_extensions below
(extensions["com.openai"].auth: CIMD, since the auth service has registration
off, with the auth service's authorize and token addresses). Claude ignores the hint. The repo's own .mcp.json is not changed: Cursor
and Grok Build read it as it is. This is the archive to upload to OpenAI's
portal and to ChatGPT desktop.

--layout portable: the Agent Plugins package (plugin.json, mcp.json, skills/,
assets/, README.md, LICENSE at the archive root, exactly one manifest). Do not
install this one in ChatGPT desktop: it carries no OpenAI sign-in hint.

Usage: python3 scripts/package.py [--mcp-url URL] [--layout codex|portable] [--dir DIR] [output.zip]
  --mcp-url  point the archive at another server (the dev connector); codex layout only
  --dir      also write the archive's files, unpacked, to DIR. CI uploads this folder as
             the run's artifact: GitHub zips an artifact itself, so uploading the .zip
             would hand people a zip inside a zip.
"""
import argparse, json, pathlib, re, sys, zipfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
SKIP = {".DS_Store", "Thumbs.db", "desktop.ini"}
EPOCH = (1980, 1, 1, 0, 0, 0)  # fixed, so the same tree always builds the same archive


def tree(folder):
    """Every file under ROOT/folder, as paths relative to ROOT, sorted."""
    base = ROOT / folder
    return sorted(p.relative_to(ROOT).as_posix() for p in base.rglob("*")
                  if p.is_file() and p.name not in SKIP and "__MACOSX" not in p.parts)


def write(z, name, data):
    info = zipfile.ZipInfo(name, EPOCH)
    info.compress_type = zipfile.ZIP_DEFLATED
    info.external_attr = 0o644 << 16
    z.writestr(info, data)


# OpenAI's sign-in hint, added to every server in the codex archive. It lives here and
# not in mcp.json: the Agent Plugins schema allows only type, url and headers on a
# remote server, and Hermes drops a server that carries anything else.
#
# OpenAI's upload refuses an oauth server without authorizationUrl and tokenUrl, and once
# they are declared it stops reading the rest from the server's OAuth metadata: "staging
# won't carry over settings you omit". So the whole configuration is declared here. Without
# authorizationResponseIssParameterSupported ChatGPT signs in as a per-connector client
# (chatgpt.com/oauth/<id>/client.json) that the auth service does not list, and the
# sign-in fails with "client is invalid".
AUTH_SERVICES = {
    "https://mcp.senpi.ai/": "https://senpi-auth-service.prod.senpi.ai",
    "https://senpi-agent-bridge.dev.senpi.ai/": "https://senpi-auth-service.dev.senpi.ai",
}
CONNECTOR_SCOPES = ["agent:read", "simulations:code", "simulations:write"]


def openai_server_extensions(url):
    for connector, auth in AUTH_SERVICES.items():
        if url.startswith(connector):
            return {"com.openai": {"auth": {
                "type": "oauth",
                "authorizationUrl": auth + "/oauth/authorize",
                "tokenUrl": auth + "/oauth/token",
                "revocationUrl": auth + "/oauth/revoke",
                "authorizationServerBase": auth,
                "authorizationResponseIssParameterSupported": True,
                "resource": url,
                "defaultScopes": ["agent:read"],
                "baseScopes": [],
                "scopesSupported": CONNECTOR_SCOPES,
                "tokenEndpointAuthMethodsSupported": ["none"],
                "oidcEnabled": True,
                "oidcScopesSupported": ["agent:chat", "agent:read", "offline_access"],
                "oidcConfigurationUrl": auth + "/.well-known/openid-configuration",
                "client": {"mode": "cimd"},
            }}}
    sys.exit(f"no auth service known for {url}: add it to AUTH_SERVICES")


def codex_members(mcp_url):
    codex = json.loads((ROOT / ".codex-plugin/plugin.json").read_text())
    codex["mcpServers"] = "./.mcp.json"  # as OpenAI's plugin docs declare it
    servers = {}
    for name, s in json.loads((ROOT / ".mcp.json").read_text())["mcpServers"].items():
        s = dict(s)
        if mcp_url:
            s["url"] = mcp_url
        s["extensions"] = openai_server_extensions(s["url"])
        servers[name] = s
    members = {
        ".claude-plugin/plugin.json": (ROOT / ".claude-plugin/plugin.json").read_bytes(),
        ".codex-plugin/plugin.json": (json.dumps(codex, indent=2, ensure_ascii=False) + "\n").encode(),
        ".mcp.json": (json.dumps({"mcpServers": servers}, indent=2) + "\n").encode(),
    }
    for path in tree("skills") + tree("assets") + ["README.md", "LICENSE"]:
        members[path] = (ROOT / path).read_bytes()
    return members


def portable_members():
    return {path: (ROOT / path).read_bytes()
            for path in ["plugin.json", "mcp.json", "README.md", "LICENSE"] + tree("skills") + tree("assets")}


def check_codex(names, read):
    need = [".claude-plugin/plugin.json", ".codex-plugin/plugin.json", ".mcp.json"]
    missing = [n for n in need if n not in names]
    if missing:
        sys.exit(f"missing: {missing}")
    for m in need[:2]:
        for ref in re.findall(r'"\./([^"]+)"', read(m).decode()):
            ref = ref.rstrip("/")
            if not any(n == ref or n.startswith(f"{ref}/") for n in names):
                sys.exit(f"{m} names ./{ref}, which is not in the archive")
    skills = sorted(n.split("/")[1] for n in names if re.fullmatch(r"skills/[^/]+/SKILL\.md", n))
    urls = [s["url"] for s in json.loads(read(".mcp.json"))["mcpServers"].values()]
    return f"{len(skills)} skills, server {', '.join(urls)}"


def check_portable(names, read):
    manifests = [n for n in names if "plugin.json" in n or "marketplace" in n]
    if manifests != ["plugin.json"]:
        sys.exit(f"expected one manifest, found {manifests}")
    cases = json.loads(read("plugin.json"))["extensions"]["com.openai"]["review"]["test_cases"]
    for group in cases.values():
        for case in group:
            extra = set(case) - {"description", "prompt", "tools_triggered", "expected_behavior"}
            if extra:
                sys.exit(f"test case has keys OpenAI rejects: {extra}")
    return f"{len(names)} files, single manifest, test cases clean"


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--mcp-url", default="")
    ap.add_argument("--layout", choices=["codex", "portable"], default="codex")
    ap.add_argument("--dir", default="")
    ap.add_argument("output", nargs="?")
    a = ap.parse_args()
    if a.layout == "portable" and a.mcp_url:
        sys.exit("--mcp-url applies to the codex layout only")
    version = json.loads((ROOT / "plugin.json").read_text())["version"]
    default = f"dist/senpi-agent-{version}.zip" if a.layout == "codex" else f"dist/senpi-agent-{version}-portable.zip"
    out = pathlib.Path(a.output or default)
    if not out.is_absolute():
        out = pathlib.Path.cwd() / out
    out.parent.mkdir(parents=True, exist_ok=True)

    members = codex_members(a.mcp_url) if a.layout == "codex" else portable_members()
    out.unlink(missing_ok=True)
    with zipfile.ZipFile(out, "w") as z:
        for name in sorted(members):
            write(z, name, members[name])

    with zipfile.ZipFile(out) as z:
        names = sorted(z.namelist())
        summary = (check_codex if a.layout == "codex" else check_portable)(names, z.read)
    print(f"{out}: {summary}")

    if a.dir:
        d = pathlib.Path(a.dir)
        if d.exists() and any(d.iterdir()):
            sys.exit(f"{d} is not empty")
        for name, data in members.items():
            f = d / name
            f.parent.mkdir(parents=True, exist_ok=True)
            f.write_bytes(data)
        print(f"{d}: {len(members)} files, unpacked")


if __name__ == "__main__":
    main()
