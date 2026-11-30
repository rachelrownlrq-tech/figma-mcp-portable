# Figma MCP Portable

让 AI 助手直接在 **Figma 桌面端**读写设计稿。一个自包含、跨平台的便携包，装好后 AI 就能用 69 个工具（建 Frame、写文字、批量生成整页、渐变、图标、设计 token 等）直接操作你的 Figma 文件。100% 本地，只走 `ws://localhost:3055`，无云、无遥测。

## 为什么做这个

原生的 aiconnect-figma-mcp 每次换电脑都要手动装包、配 mcp.json、装技能、导插件，步骤多且绑定某个 AI 客户端。这个仓库把整套东西打包成**一个可移植单元**，并配了**通用安装脚本**——任何 AI 助手（Claude Code / Cursor / Copilot / WorkBuddy 等）照着 `INSTALL.md` 就能装，不需要专属技能。

## 组成

```
figma-mcp-portable/
├── install.py           # 通用安装器（核心，AI 无关，跨平台）
├── install.ps1          # Windows 一条命令入口
├── install.sh           # macOS/Linux 一条命令入口
├── INSTALL.md           # 给 AI / 人看的安装说明书
├── bundle/              # 便携包本体
│   ├── node_modules/    # aiconnect-figma-mcp v1.3.0 定制版 + 依赖（69 工具）
│   ├── figma-plugin/    # 导入 Figma 桌面端的插件源码
│   └── scripts/figma-client.mjs  # 通用 stdio 客户端
└── skills/              # 可选的两个技能
    ├── figma/           # Figma 设计技能
    └── figma-mcp-installer/  # "安装 Figma MCP"技能
```

## 快速开始

### 方式一：克隆后安装（推荐）

```bash
git clone https://github.com/rachelrownlrq-tech/figma-mcp-portable
cd figma-mcp-portable
python install.py            # 自动探测客户端；或 --client workbuddy/claude/cursor/generic
```

Windows PowerShell：
```powershell
.\install.ps1
```

### 方式二：直接粘贴一条命令（无需 clone）

Windows PowerShell：
```powershell
irm https://raw.githubusercontent.com/rachelrownlrq-tech/figma-mcp-portable/main/install.ps1 | iex
```

macOS / Linux：
```bash
curl -fsSL https://raw.githubusercontent.com/rachelrownlrq-tech/figma-mcp-portable/main/install.sh | bash
```

### 让 AI 帮你装

把这个仓库网址发给任意 AI，说一句：**"按这个仓库的 INSTALL.md 帮我安装 Figma MCP"**。它会读取说明书、执行安装、验证工具加载。

## 装完还需一步（Figma 强制 GUI）

Figma 插件必须由人在桌面端导入一次，脚本无法代替：

1. 打开 **Figma 桌面端**（浏览器版不行）
2. 菜单 → Plugins → Development → Import plugin from manifest…
3. 选 `bundle/figma-plugin/manifest.json`
4. 运行插件，复制 channel id
5. **重启你的 AI 客户端**（新 MCP 工具只在会话启动时加载）
6. 新会话先 `get_status`，再 `join_channel`（无参自动探测）

## 重要说明

- server 与插件必须配套：本仓库用的是同一套 v1.3.0 定制版（含 batch_ops/@ref/渐变增强）。**不要**用 npm 官方版替换 `aiconnect-figma-mcp`，否则工具和插件对不上。
- Node >= 18 必需。安装器优先用 AI 客户端自带的 node，其次用 PATH 里的 node。
- 换电脑只需拷贝本仓库目录（或 `git clone`）后跑安装命令，无任何硬编码用户名/路径。

完整安装与排错见 [INSTALL.md](INSTALL.md)。
