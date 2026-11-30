# Installation guide

This file is written for **any AI assistant** as well as humans. An AI assistant
given this repository should be able to perform the whole installation by
following the steps below. No WorkBuddy-specific skill is required.

## Goal

Install a local MCP server (`aiconnect-figma-mcp`, v1.3.0 customized build, 69
tools) so the AI client can read and edit the current Figma Desktop file. The
connection is: AI client ↔ MCP server (stdio) ↔ embedded relay on
`ws://localhost:3055` ↔ Figma Desktop plugin, paired by a channel code.

## Prerequisites

- Python 3 (to run `install.py`). Windows: `python` / `py`, macOS/Linux: `python3`.
- Node >= 18. The installer can use a client-bundled node (e.g. WorkBuddy ships
  one under `~/.workbuddy/binaries/node/versions/`) or a system node on PATH.
- Figma **desktop** app (the browser version cannot import local plugins).

## Step 1 - Get the repository

If on GitHub:

```bash
git clone https://github.com/rachelrownlrq-tech/figma-mcp-portable figma-mcp-portable
cd figma-mcp-portable
```

Or download the zip from the repo page and unzip it. The folder must contain
`install.py`, `bundle/`, and `skills/`.

## Step 2 - Run the universal installer

```bash
python install.py
```

The installer auto-detects the target client and prints what it did. To target a
specific client explicitly:

| Client | Command | What gets written |
|---|---|---|
| Auto (default) | `python install.py` | guesses from existing client dirs |
| WorkBuddy | `python install.py --client workbuddy` | `~/.workbuddy/mcp.json` + skills |
| Claude Desktop | `python install.py --client claude` | `claude_desktop_config.json` + skills |
| Cursor | `python install.py --client cursor` | `~/.cursor/mcp.json` |
| Other | `python install.py --client generic` | prints JSON to paste into your client |

For a nonstandard node path: `python install.py --node /path/to/node`.

Confirm the output shows `Config : wrote <path>` and a Node path.

## Step 3 - Verify the server side (no Figma needed)

```bash
cd bundle
node scripts/figma-client.mjs list
```

Expect `TOOL COUNT: 69` followed by tool names. If this fails, re-check the Node
path and that `bundle/node_modules/aiconnect-figma-mcp/dist/server.js` exists.

## Step 4 - Import the plugin in Figma (manual, one time)

This step cannot be automated — Figma requires a GUI action. Tell the user:

1. Open Figma **Desktop**.
2. Menu → Plugins → Development → Import plugin from manifest…
3. Select `<repo>/bundle/figma-plugin/manifest.json`.
4. Run it via Plugins → Development → AIConnect for Figma; copy the channel id.

## Step 5 - Restart the AI client

MCP tools load only at session start. Fully quit and restart the client. In the
new session, call `get_status` then `join_channel` (no arguments = auto-detect).
A successful status returns a document name and page name.

## Verification checklist

- [ ] `python install.py` reported a written config path.
- [ ] `figma-client.mjs list` shows 69 tools.
- [ ] Plugin imported in Figma Desktop and running.
- [ ] AI client restarted.
- [ ] `get_status` returns a document/page (not empty).

## Troubleshooting

| Symptom | Fix |
|---|---|
| `get_status` empty | Plugin not running, wrong channel, or relay stuck. Restart relay / plugin; channel code drifts on reconnect, so re-discover. |
| Plugin panel red | Normal before an agent attaches; just call `get_status`. |
| Tools not visible in client | Client not restarted after install. Restart it. |
| `server.js not found` | `--bundle` must point at the repo root (the folder containing `bundle/`). |
| Node not found | Install Node 18+, or pass `--node`, or launch the AI client once if it bundles node. |
| Config parse warning | Existing config was malformed; installer rewrote it with only `aiconnect-figma` preserved from the new entry. Re-add other servers if needed. |

## Notes for AI assistants executing this

- Do not ask the user whether the plugin "looks connected" — a red panel just
  means no agent is attached yet. Call `get_status` yourself first.
- Use `join_channel` with no arguments to auto-detect the running plugin.
- Before any write operation, call `probe` / `get_document_info` and confirm the
  document name, page, and target frame. Pin writes with `FIGMA_CHANNEL=<code>`
  when multiple plugins are open.
- To move to another machine, copy the whole repo folder and re-run Step 2. No
  paths are hard-coded.
