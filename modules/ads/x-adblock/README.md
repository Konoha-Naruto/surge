# X / Twitter 去广告（本机 Surge 版）

从 [Reukix/mitmhub](https://github.com/Reukix/mitmhub) 的 `presets/x-adblock` 模块移植到 Surge，**纯本机**运行，不需要 mitmhub 服务端。

## 做了什么

- `[MITM]` 追加 `x.com, *.x.com, twitter.com, *.twitter.com`
- `[Script]`（http-request）本地拦截 `/1.1/promoted_content/*` 广告上报，直接回 `200 {}`
- `[Script]`（http-response，requires-body）清理 GraphQL 响应里的推广条目：
  `entry_id` / `entryId` 以 `promoted` 开头，或带 `promoted_metadata` / `promotedMetadata` / `promoted_trend` / `promotedTrend` 的条目会被移除

两个脚本共用同一个 `x_adblock.js`：没有 `$response` 时按 http-request 处理，有 `$response` 时按 http-response 处理。

## 与 mitmhub 原版的差异

- 去掉 `$module.addStat(...)`（Surge 没有该 API），改为 `console.log`
- 拦截广告上报从 `block-logs.js` 合并进同一个脚本（Surge 的 URL Rewrite 只有 `reject`，不能回自定义 body）
- 其余判定逻辑与 `strip-ads.js` 保持一致

## 注意

- 需要 Surge 的 MITM「解密 HTTPS」已启用（用 Surge 自己的证书，已信任 Settings → 关于本机 → 证书信任）
- 不要同时在 profile 的 `[MITM] hostname` 里排除 `x.com` / `twitter.com`（如 `-x.com`），否则 Surge 不会解密这些域名
- 如果同时装了其他 X/Twitter 去广告模块，只留一个即可（Surge 同一请求只跑第一个匹配的 http-response 脚本）
