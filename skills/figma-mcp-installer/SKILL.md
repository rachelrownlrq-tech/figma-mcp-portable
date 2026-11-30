---
name: figma-mcp-installer
description: Install or re-enable the local AIConnect-for-Figma MCP connection on a Windows/Mac/Linux machine from a portable bundle, so the agent can read and edit designs directly in Figma Desktop. This skill should be used when the user asks to install/setup/enable/rebuild the Figma MCP connection, wants to activate the portable figma-mcp bundle on a new computer, says phrases like "install Figma MCP", "set up Figma connection", "enable Figma editing", or reports that Figma MCP tools are missing after switching machines. Do NOT use for Figma design work itself (use the `figma` skill for that).
agent_created: true
---

# Figma MCP Installer

## Overview

Installs the AIConnect-for-Figma connection from a self-contained `figma-mcp` bundle. The connection has three parts: an MCP server (stdio) with an embedded relay on `ws://localhost:3055`, and a plugin running inside Figma Desktop, paired by a channel code. This skill automates the machine side; the Figma-desktop plugin import remains a one-time manual step because Figma requires a GUI action.

## When to use

- User asks to install, set up, enable, or rebuild the Figma MCP connection.
- User is on a new computer and wants Figma design editing restored quickly.
- Figma MCP tools are absent after a machine/user change.
- User provides a `figma-mcp` bundle folder and wants it activated.

Do NOT trigger for actual design/editing tasks in Figma — route those to the `figma` skill.

## Key facts

- The bundle is self-contained: `node_modules/` (aiconnect-figma-mcp v1.3.0 customized build, 69 tools), `figma-plugin/`, `scripts/figma-client.mjs`, `skill-bundle/`, `README.md`.
- The bundled server and plugin MUST stay together. Never replace the package with an npm "official" version — tools and plugin would mismatch and the batch_ops / gradient / @ref enhancements would break.
- Node 18+ is required. Prefer the WorkBuddy-bundled node (newest under `~/.workbuddy/binaries/node/versions/`), fall back to node on PATH.
- Embedding relay: the server hosts the relay itself and degrades to a relay client if port 3055 is already taken, so no separate relay process is normally needed.
- `mcp.json` lives at `~/.workbuddy/mcp.json`; new MCP tools load only when a WorkBuddy session starts, so a restart is required after install.

## Workflow

### Step 1 — Locate the bundle

Run `scripts/install.py` with the bundle path. If no path is given, the script auto-searches: the argument, `FIGMA_MCP_BUNDLE` env var, current directory, `~/Downloads`, `~/Desktop`, `~/Documents`, `~/.workbuddy`, and (on Windows) drive roots to depth 3.

```bash
python <skill-dir>/scripts/install.py                # auto-detect
python <skill-dir>/scripts/install.py "D:/usb/figma-mcp"  # explicit path
```

If auto-detection fails, ask the user where they copied the `figma-mcp` folder and re-run with that path. Do not proceed without a valid bundle.

### Step 2 — Confirm the script result

The script prints the resolved bundle, node executable, the `mcp.json` path written, and the installed skill path. Verify `~/.workbuddy/mcp.json` contains an `aiconnect-figma` entry with `command` = node path and `args` = absolute `server.js` path. The script merges, so other MCP servers are preserved.

### Step 3 — Verify the server side (optional but recommended)

Before telling the user to touch Figma, confirm all 69 tools load. This does not require the Figma plugin to be online:

```bash
cd <bundle>
node scripts/figma-client.mjs list
```

Expect a "TOOL COUNT: 69" line. If it fails, re-check node and the server.js path.

### Step 4 — Give the user the one manual Figma step

Convey these exact points:

1. Open Figma **Desktop** (the browser version cannot import plugins).
2. Menu → Plugins → Development → Import plugin from manifest…
3. Select `<bundle>/figma-plugin/manifest.json`.
4. Run the plugin (Plugins → Development → AIConnect for Figma) and copy the channel id it displays.
5. **Restart WorkBuddy** so the new MCP tools load into the session.
6. In the new session, call `get_status`, then `join_channel` (no arguments = auto-detect the running plugin).

### Step 5 — Verification after restart

In the fresh session, `get_status` should return a document name and page. If it returns empty, the plugin is not running / the channel is wrong / relay is stuck. Restarting the relay process forces the plugin to reconnect; channel codes drift on reconnect, so re-discover with `join_channel` (no args) or `figma-client.mjs channels`.

## Portability notes

- To move to another machine: copy the whole `figma-mcp` folder (or this skill + bundle) to any path, then say "install Figma MCP". No hardcoded usernames or node versions — `install.py` detects both.
- Re-running is safe: only the `aiconnect-figma` key in `mcp.json` is touched, and the `figma` skill directory is refreshed.
- The `figma` skill (design work) and this installer skill are separate: this one builds the connection; that one does the designing.

## Resources

- `scripts/install.py` — cross-platform installer. Locates the bundle and node, writes/merges mcp.json, installs the figma skill, prints Figma-side steps.
- See `references/portable-bundle.md` for the bundle contents and distribution checklist.
