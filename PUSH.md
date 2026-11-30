# Push to GitHub & share with teammates

Repo URL (already filled into README / INSTALL / install scripts):

    https://github.com/rachelrownlrq-tech/figma-mcp-portable

All placeholders have been replaced. The local git repo has the commits ready.

## 1. One-time git authentication (if push asks for credentials)

This machine has git but not the GitHub CLI (`gh`). Use a Personal Access Token:

1. GitHub → avatar → Settings → Developer settings → Personal access tokens → Tokens (classic)
2. Generate new token → check the `repo` scope → copy it.
3. On push, username = your GitHub name, password = paste the PAT.

To avoid re-entering it, cache the credential once:

```bash
git config --global credential.helper manager
```
(Windows will store it in Credential Manager; on Mac use `osxkeychain`, Linux `store`.)

## 2. Push

From this folder:

```bash
git remote add origin https://github.com/rachelrownlrq-tech/figma-mcp-portable.git
git branch -M main
git push -u origin main
```

If `origin` already exists, replace the first line with:
`git remote set-url origin https://github.com/rachelrownlrq-tech/figma-mcp-portable.git`

## 3. Verify

Open `https://github.com/rachelrownlrq-tech/figma-mcp-portable` — it should show
README.md, install.py, install.ps1, install.sh, INSTALL.md, bundle/ and skills/.

To make it **public** (so teammates can download without access setup):
repo Settings → scroll to "Danger Zone" → "Change repository visibility" →
"Make public". Public repos allow the raw one-liners below to work for anyone.

## 4. Share with teammates

Public repo — no access setup needed. Teammates install with one line:

```powershell
# Windows
irm https://raw.githubusercontent.com/rachelrownlrq-tech/figma-mcp-portable/main/install.ps1 | iex
```

```bash
# macOS / Linux
curl -fsSL https://raw.githubusercontent.com/rachelrownlrq-tech/figma-mcp-portable/main/install.sh | bash
```

Or tell their AI: "clone https://github.com/rachelrownlrq-tech/figma-mcp-portable and follow INSTALL.md to install Figma MCP".

## 5. Keep it updated

After changing the bundle (new plugin build / tools), from this folder:

```bash
git add -A && git commit -m "Update bundle" && git push
```

Teammates update with `git pull` then re-run `python install.py`.
