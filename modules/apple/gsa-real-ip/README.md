# Apple GSA 真实 IP（Surge）

修复 **iPadn / TestFlightKit** 等 TestFlight 工具的网络预检把 Surge 判为
「被代理接管（命中 fake-IP）→ GSA 不可达」的问题。

## 原因

这些工具会直接 `getaddrinfo("gsa.apple.com")` 检查解析结果：只要 A/AAAA 落在
`198.18.0.0/15`（Surge Fake-IP 段），不管 HTTPS 是否真的通，都判定 `reachable = false`
并提示「GSA 不可达：疑似代理/VPN 拦截」。

预检里的 `GET https://gsa.apple.com/grandslam/GsService2/lookup` 本身返回 `404 · 0 B`
是正常的（Apple 需要带 Store User-Agent 才响应），不代表网络坏了。
真正的问题只是 `gsa.apple.com` 被解析成了 Fake-IP。

## 修复

模块做两件事：

- `[General] always-real-ip = %APPEND% gsa.apple.com`：让 Surge 对 `gsa.apple.com`
  返回真实 IP（走正常 DoH 解析），不再返回 `198.18.x.x`。
- `[Rule] DOMAIN,gsa.apple.com,DIRECT`：显式直连，避免被其他规则集改道。

## 安装

```
https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/apple/gsa-real-ip/AppleGSARealIP.sgmodule
```

也可以直接打开：

[一键安装](surge:///install-module?url=https%3A%2F%2Fraw.githubusercontent.com%2FKonoha-Naruto%2Fsurge%2Fmain%2Fmodules%2Fapple%2Fgsa-real-ip%2FAppleGSARealIP.sgmodule)

## 验证

1. 安装并启用模块后，回 iPadn 重新跑一次「网络预检」。
2. 预期：`fake-IP` 显示「未命中」，`判定` 显示「网络正常；裸 GET 404 属正常（需要 Store UA）」，
   橙色 GSA 警告消失。

## 等价手动修改

如果不想用模块，也可以直接在当前 Profile 的 `[General]` 里修改：

```ini
always-real-ip = ..., gsa.apple.com
```

然后 `[Rule]` 里确认有：

```ini
DOMAIN,gsa.apple.com,DIRECT
```
