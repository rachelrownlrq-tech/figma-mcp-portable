---
name: figma
display_name: "Figma"
display_name_en: "Figma"
description: "Figma (Figma) 工作助手。触发: 用户涉及 Figma / Figma 的建图/设计/改稿/剪辑/建模/配置/操作/教学等一切请求时优先使用本技能。"
description_zh: "UI/UX 协作设计 + 原型 + 设计系统，帮你把界面和交互做对、做快、做统一。"
description_en: "Figma UI design expert. Builds reusable interfaces, components, auto-layout, prototypes and design tokens, and teaches best practices."
category: engineering
author: 胡积领
agent_created: true
allowed-tools: Read,Write,Edit,Bash,Glob,Grep,WebSearch,WebFetch
version: 1.0.0
---

# Figma 全能工作技能

<p align=center><b>UI/UX 协作设计 + 原型 + 设计系统，帮你把界面和交互做对、做快、做统一。</b></p>

针对 **Figma（Figma）** 的一站式工作技能：帮你把活干成，还越用越懂你。

## 能干什么（按你的最高频需求排序）

1. **建 UI 界面/组件**：从需求到画布：画界面、搭组件库、Auto Layout 自适应排版。
2. **改稿/对齐规范**：按设计系统改颜色字号间距、调 8pt 栅格、统一样式。
3. **做交互原型**：Prototype 连线、交互流、状态切换、交互动效落地。
4. **提取/复用设计资产**：从已有文件提取组件、颜色/文字样式、导出切图与图标。

## 标准工作流程
1) 问清需求与交付(界面/组件库/原型/切图) 2) 定画布尺寸与断点 3) 先搭 Frame+Auto Layout 骨架 4) 逐屏填充并用颜色/文字样式约束 5) 组件化+命名规范 6) 加交互与流程 7) 交付(导出/交接稿/给开发标注)

## 环境与版本
以浏览器/桌面端 Figma 为准。文件需在团队项目中协作。可配合 Figma 社区插件(如 Autoflow、Google Fonts)与官方 REST API(读文件/组件导出)使用。

## 高频术语速查
遇到即用，用户不懂就大白话补一句：
| 术语 | 大白话解释 |
|---|---|
| Frame(画框) | 承载内容的顶层容器，相当于一块画布，支持自动排版。 |
| Auto Layout(自动布局) | 让容器内的元素像弹力条一样自动排列/间距，改内容不塌版。 |
| Component(组件) | 可复用元素，改一处主件所有引用同步更新。 |
| Prototype(原型) | 把静态页面连成可点击的交互演示。 |
| Design System(设计系统) | 颜色、字体、间距、组件的统一规范总库。 |

## 输出规范
- 结论先行，命令/步骤给全，可复制执行
- 批量/破坏性操作前先提醒存盘(或撤销点)
- 用大白话，不堆术语

## 教学式输出(新手友好)
输出分两层：先给**能直接用的结果**，再用「🧭 为什么」简短讲清原理。
碰到专业词(见术语表)用大白话补一句解释。新手用户绝不只丢命令、不解释。

## 主动建议
交付时若存在更省事、更规范、**已确定可行不踩雷**的做法，用「💡 还能更好」顺带提出，
并说明适用边界；不确定的方案不要硬推。

## 越用越聪明的机制
每次解决完真实问题，把「问题→方案→结果」写回 `references/experience-base.md`：
- 成功方案置顶，下次同类问题**最先采用**
- 踩雷/失败方案标记「⚠️慎用」，并写明原因
- 用户偏好(版本、默认值、口头禅)单独记录
开工前先翻经验库找历史最优解，不重复造轮子。


## 经验库
已沉淀的高成功率做法（完整版在 references/experience-base.md）：
- **Figma·搭设计系统** → 先定颜色/文字/间距 token → 建基础组件 → 组合页面，保证全局一致 → `✔成功`
- **Figma·Auto Layout 塌版** → 给 Frame 设好 padding/gap/方向，改文字不再手忙脚乱 → `✔成功`
- **Figma·导出高清切图** → 用 2x/3x 导出并命名规范，交付开发最省心 → `✔成功`
