#!/usr/bin/env python3
"""Cross-platform installer for the portable AIConnect-for-Figma bundle.

Finds the bundle, locates Node, writes ~/.workbuddy/mcp.json (merging any
existing servers), installs the `figma` skill, and prints the remaining
manual step for Figma desktop. Safe to re-run.

Usage:
    python install.py [BUNDLE_PATH]
    python install.py --bundle "D:/drive/figma-mcp"
    FIGMA_MCP_BUNDLE="D:/drive/figma-mcp" python install.py
"""

import argparse
import json
import os
import shutil
import sys
from pathlib import Path

MARKER = "node_modules/aiconnect-figma-mcp/dist/server.js"
SERVER_REL = "node_modules/aiconnect-figma-mcp/dist/server.js"


def find_bundle(explicit: str | None) -> Path:
    """Resolve the portable bundle path from arg, env, cwd, or common spots."""
    candidates = []
    if explicit:
        candidates.append(Path(explicit))
    env = os.environ.get("FIGMA_MCP_BUNDLE")
    if env:
        candidates.append(Path(env))
    candidates.append(Path.cwd())
    home = Path.home()
    for base in [
        home,
        home / "Downloads",
        home / "Desktop",
        home / "Documents",
        home / ".workbuddy",
    ]:
        candidates.append(base / "figma-mcp")
    # Walk drive roots on Windows for a figma-mcp folder (depth <= 3).
    if sys.platform == "win32":
        import string

        for letter in string.ascii_uppercase:
            root = Path(f"{letter}:\\")
            if not root.exists():
                continue
            candidates.append(root / "figma-mcp")
            try:
                for child in root.iterdir():
                    if child.is_dir():
                        candidates.append(child / "figma-mcp")
                        try:
                            for sub in child.iterdir():
                                if sub.is_dir():
                                    candidates.append(sub / "figma-mcp")
                        except PermissionError:
                            pass
            except (PermissionError, OSError):
                pass

    seen = set()
    for c in candidates:
        try:
            c = c.resolve()
        except OSError:
            continue
        if str(c) in seen:
            continue
        seen.add(str(c))
        if (c / MARKER).is_file():
            return c
    return None


def find_node() -> str | None:
    """Prefer WorkBuddy-bundled node (newest), then node on PATH."""
    home = Path.home()
    wb_root = home / ".workbuddy" / "binaries" / "node" / "versions"
    if wb_root.is_dir():
        versions = sorted(
            [d for d in wb_root.iterdir() if d.is_dir()],
            key=lambda p: p.name,
            reverse=True,
        )
        for d in versions:
            exe = d / ("node.exe" if sys.platform == "win32" else "node")
            if exe.is_file():
                return str(exe)
    found = shutil.which("node")
    return found


def merge_mcp_json(wb_dir: Path, node_exe: str, server_js: str) -> Path:
    mcp_path = wb_dir / "mcp.json"
    data = {"mcpServers": {}}
    if mcp_path.is_file():
        try:
            existing = json.loads(mcp_path.read_text(encoding="utf-8"))
            if isinstance(existing.get("mcpServers"), dict):
                data["mcpServers"] = existing["mcpServers"]
        except Exception:
            print(f"  ! Could not parse existing {mcp_path}; rewriting it.")
    data["mcpServers"]["aiconnect-figma"] = {
        "command": node_exe,
        "args": [server_js],
    }
    wb_dir.mkdir(parents=True, exist_ok=True)
    mcp_path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    return mcp_path


def install_skill(bundle: Path, wb_dir: Path) -> Path | None:
    src = bundle / "skill-bundle"
    if not src.is_dir():
        return None
    dst = wb_dir / "skills" / "figma"
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists():
        shutil.rmtree(dst)
    shutil.copytree(src, dst)
    return dst


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("bundle_pos", nargs="?", help="path to figma-mcp bundle")
    ap.add_argument("--bundle", dest="bundle_opt", help="path to figma-mcp bundle")
    args = ap.parse_args()

    print("== AIConnect for Figma - installer ==")
    bundle = find_bundle(args.bundle_opt or args.bundle_pos)
    if not bundle:
        print(
            "ERROR: figma-mcp bundle not found. Pass its path:\n"
            '  python install.py "D:/path/to/figma-mcp"\n'
            "or set FIGMA_MCP_BUNDLE."
        )
        return 1
    print(f"  Bundle : {bundle}")

    server_js = str(bundle / SERVER_REL)
    node_exe = find_node()
    if not node_exe:
        print("ERROR: Node >= 18 not found. Install Node.js or launch WorkBuddy once, then retry.")
        return 1
    print(f"  Node   : {node_exe}")

    wb_dir = Path.home() / ".workbuddy"
    mcp_path = merge_mcp_json(wb_dir, node_exe, server_js)
    print(f"  MCP    : wrote {mcp_path}")

    skill_dst = install_skill(bundle, wb_dir)
    if skill_dst:
        print(f"  Skill  : installed {skill_dst}")

    manifest = bundle / "figma-plugin" / "manifest.json"
    print()
    print("== Machine side done. One manual step in Figma desktop ==")
    print("  1) Open Figma DESKTOP (browser version cannot import plugins).")
    print("  2) Menu -> Plugins -> Development -> Import plugin from manifest...")
    print(f"  3) Select: {manifest}")
    print("  4) Run the plugin; copy the channel id it shows.")
    print("  5) RESTART WorkBuddy so the new MCP tools load.")
    print("  6) In the new session: call get_status, then join_channel (no args).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
