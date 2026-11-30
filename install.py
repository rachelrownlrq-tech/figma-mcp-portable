#!/usr/bin/env python3
"""AIConnect for Figma - universal installer (AI-agnostic, cross-platform).

Sets up the local MCP connection that lets an AI agent read and edit designs
directly in Figma Desktop. Works on Windows / macOS / Linux and can be run by
a human or by any AI assistant (Claude Code, Cursor, Copilot, WorkBuddy, ...).

What it does
  1. Locates the bundled server (relative to this script, no hard-coded paths).
  2. Finds Node >= 18 (client-bundled node first, then node on PATH).
  3. Writes/merges the MCP config for the chosen client.
  4. Copies skills into the client's skills dir when applicable.
  5. Prints the one manual step required in Figma Desktop.

Usage
  python install.py                          # auto-detect client, bundle next to script
  python install.py --client claude          # write Claude Desktop config
  python install.py --client cursor          # write Cursor config
  python install.py --client workbuddy       # write WorkBuddy config + skills
  python install.py --client generic         # just print the config JSON
  python install.py --bundle /path/to/repo   # explicit repo/bundle location
  python install.py --node /path/to/node     # explicit node executable

Safe to re-run: only the 'aiconnect-figma' key is touched in any config.
"""

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

SERVER_REL = Path("bundle") / "node_modules" / "aiconnect-figma-mcp" / "dist" / "server.js"
MANIFEST_REL = Path("bundle") / "figma-plugin" / "manifest.json"


def find_node(explicit: str | None) -> str | None:
    if explicit:
        p = Path(explicit)
        if p.is_file():
            return str(p.resolve())
        # allow just a directory
        for name in ("node.exe", "node"):
            if (p / name).is_file():
                return str((p / name).resolve())
    home = Path.home()
    # WorkBuddy-bundled node (newest first)
    wb_root = home / ".workbuddy" / "binaries" / "node" / "versions"
    if wb_root.is_dir():
        for d in sorted([x for x in wb_root.iterdir() if x.is_dir()], reverse=True):
            # Prefer lowercase name; on case-insensitive FS resolve pick the
            # canonical spelling so configs look clean.
            for name in ("node.exe", "node", "Node.exe", "node.EXE"):
                for exe in d.glob(name):
                    if exe.is_file():
                        return str(exe)
    found = shutil.which("node")
    if found:
        return found
    print("ERROR: Node >= 18 not found. Install Node.js (https://nodejs.org) "
          "or launch your AI client once if it bundles node, then retry.")
    return None


def client_config_path(client: str) -> tuple[Path | None, str]:
    """Return (config_path, format). format: json | print-only."""
    home = Path.home()
    appdata = os.environ.get("APPDATA", str(home / "AppData" / "Roaming"))
    if sys.platform == "win32":
        claude = Path(appdata) / "Claude" / "claude_desktop_config.json"
    elif sys.platform == "darwin":
        claude = home / "Library" / "Application Support" / "Claude" / "claude_desktop_config.json"
    else:
        claude = home / ".config" / "Claude" / "claude_desktop_config.json"

    mapping = {
        "claude": (claude, "json"),
        "cursor": (home / ".cursor" / "mcp.json", "json"),
        "workbuddy": (home / ".workbuddy" / "mcp.json", "json"),
        "generic": (None, "print-only"),
    }
    return mapping.get(client, mapping["generic"])


def write_config(path: Path | None, node: str, server_js: str, fmt: str, client: str) -> None:
    entry = {"command": node, "args": [server_js]}
    if fmt == "print-only":
        print("\n== Add this to your AI client's MCP config ==")
        print(json.dumps({"mcpServers": {"aiconnect-figma": entry}}, indent=2, ensure_ascii=False))
        return
    data = {"mcpServers": {}}
    if path.is_file():
        try:
            existing = json.loads(path.read_text(encoding="utf-8"))
            if isinstance(existing.get("mcpServers"), dict):
                data["mcpServers"] = existing["mcpServers"]
        except Exception:
            print(f"  ! Could not parse existing {path}; rewriting it.")
    data["mcpServers"]["aiconnect-figma"] = entry
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"  Config : wrote {path}")


def install_skills(repo: Path, client: str) -> None:
    if client not in ("workbuddy", "claude"):
        return
    src_root = repo / "skills"
    if not src_root.is_dir():
        return
    if client == "workbuddy":
        dst_root = Path.home() / ".workbuddy" / "skills"
    else:
        dst_root = Path.home() / ".claude" / "skills"
    dst_root.mkdir(parents=True, exist_ok=True)
    for skill in ("figma", "figma-mcp-installer"):
        src = src_root / skill
        if not src.is_dir():
            continue
        dst = dst_root / skill
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
        print(f"  Skill  : installed {dst}")


def main() -> int:
    ap = argparse.ArgumentParser(description="Install the AIConnect-for-Figma MCP connection.")
    ap.add_argument("--client", choices=["auto", "claude", "cursor", "workbuddy", "generic"],
                    default="auto", help="target AI client (default: auto-detect)")
    ap.add_argument("--bundle", help="path to repo root or bundle dir (default: script location)")
    ap.add_argument("--node", help="explicit node executable path")
    args = ap.parse_args()

    print("== AIConnect for Figma - universal installer ==")

    # Resolve repo root: explicit, else directory containing this script.
    script_dir = Path(__file__).resolve().parent
    repo = Path(args.bundle).resolve() if args.bundle else script_dir
    server_js = repo / SERVER_REL
    if not server_js.is_file():
        # maybe --bundle points at bundle/ itself
        alt = repo / "node_modules" / "aiconnect-figma-mcp" / "dist" / "server.js"
        if alt.is_file():
            server_js = alt
        else:
            print(f"ERROR: server.js not found under {repo}. "
                  "Point --bundle at the repo root (contains bundle/).")
            return 1
    server_js_str = str(server_js)

    node = find_node(args.node)
    if not node:
        return 1
    print(f"  Node    : {node}")

    client = args.client
    if client == "auto":
        home = Path.home()
        if (home / ".workbuddy").exists():
            client = "workbuddy"
        elif (home / ".cursor").exists():
            client = "cursor"
        else:
            client = "claude"
        print(f"  Client  : auto-detected -> {client}")
    else:
        print(f"  Client  : {client}")

    cfg_path, fmt = client_config_path(client)
    write_config(cfg_path, node, server_js_str, fmt, client)
    install_skills(repo, client)

    manifest = repo / MANIFEST_REL
    if not manifest.is_file():
        manifest = repo / "figma-plugin" / "manifest.json"

    print()
    print("== Machine side done. One manual step in Figma Desktop ==")
    print("  1) Open Figma DESKTOP (browser version cannot import plugins).")
    print("  2) Plugins -> Development -> Import plugin from manifest...")
    print(f"  3) Select: {manifest}")
    print("  4) Run the plugin; copy the channel id it shows.")
    print("  5) RESTART your AI client so the new MCP tools load.")
    print("  6) In a new session: call get_status, then join_channel (no args).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
