# Figma 经验库
> 越用越聪明的核心记忆。每次真实解决问题后把新条目写到最上方"高频/成功"区。
> 同类问题再次出现时，先从这里取经验。

## ✅ 已验证成功（置顶, 优先采用）
- **Figma·搭设计系统** → 先定颜色/文字/间距 token → 建基础组件 → 组合页面，保证全局一致 → `✔成功`
- **Figma·Auto Layout 塌版** → 给 Frame 设好 padding/gap/方向，改文字不再手忙脚乱 → `✔成功`
- **Figma·导出高清切图** → 用 2x/3x 导出并命名规范，交付开发最省心 → `✔成功`

## ⚠️ 慎用/踩雷记录
- **set_gradient_fill 渐变变白→黑** → stops 的 color **必须带 `a` 字段**（如 `{r,g,b,a:1}`）；缺 a 时整条渐变被插件解析失败，回退成默认 #ffffff→#000000。纯色 set_fill_color 不受影响。修复：给每个 stop 补 a:1 后重设。→ `⚠️慎用`
- **aiconnect-figma-mcp 长连接批量写卡死** → 单进程内 initialize+join+连续 batch_ops 易挂起（"Must join a channel"/超时）；改为每个 batch 独立 spawn 客户端进程、join 后单次调用即退，稳定。
- **插件端偶发卡死** → 连续 `get_status` 超时且换 channel 无效时，停止监听 3055 的 relay 进程（PID 属 node server.js relay），下次连接自动重启、插件重连恢复；channel code 会漂移，用 list_channels（ws 发 `{type:'list_channels'}`）重新发现。
- **set_stroke_color 报"cannot convert to object"** → 描边参数格式与 set_fill_color 不同，传 `{nodeId,r,g,b,weight}` 会失败；描边非必需时可省略，不影响主体。

## 👤 用户偏好
（记录用户的常用参数、默认值、命名习惯、口头禅）
