# WeTalk 每日签到与视频奖励（Surge）

WeTalk App **每日签到 + 5 次视频奖励 + 邀请码回填**，移植自
[ZenmoFeiShi/Qx · wetalk](https://github.com/ZenmoFeiShi/Qx)。

原脚本是 Quantumult X 的 `script-request-header` + `script-response-body` + `task_local`，这里加了一层 Surge
兼容层（`$prefs` / `$task.fetch` / `$notify` → `$persistentStore` / `$httpClient` / `$notification`），业务逻辑保持上游原样。

## 文件

| 文件 | 说明 |
|---|---|
| `WeTalk.sgmodule` | Surge 模块（1 条请求抓取脚本 + 1 条响应抓取脚本 + 1 条 cron + MITM） |
| `wetalk.js` | 构建产物：上游源码 + Surge 兼容层，**不要手改** |
| `src/build.py` | 拉上游最新 `wetalk.js`，套兼容层，输出上一级 |

## 安装

```
https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/tools/wetalk/WeTalk.sgmodule
```

Surge → 模块 → 从 URL 安装。

## 使用步骤

1. 安装模块，确认 MITM 生效（模块自带 `api.wetalkapp.com`）。
2. 打开 WeTalk App →「我的」页，让余额 / 资料请求走一遍（`queryBalanceAndBonus` / `getProfile` 等）。抓到后收到 `新版 CK 已获取` 通知（新账号必弹；同一账号 1 小时内只弹一次，抓取本身每次都会保存）。
3. 打开一次邀请码页，响应里的 `inviteCode` 会被自动保存（`邀请码已保存` 通知）；允许绑定邀请人的账号会在定时任务里自动回填。
4. 之后保持 Surge 运行即可：每天 08:55 自动签到 + 领 5 次视频奖励，结果通过通知汇总（每个账号的出口、余额、签到、视频、邀请码、最新余额）。

## 定时任务

| 任务 | cron | 说明 |
|---|---|---|
| WeTalk-每日任务 | `55 8 * * *` | 与上游 QX 配置一致；每个账号领 5 次视频奖励、间隔 30 秒，多账号间隔 3 秒；`timeout=1200`，`wake-system=true` |

## 与 QX 版的差异

- **请求出口**：上游用 QX 策略名 `𝑷𝒓𝒐𝒙𝒚`（代理）和 `direct`（直连）。Surge 里 `direct` 映射为内置策略 `DIRECT`；`𝑷𝒓𝒐𝒙𝒚` 不指定 `policy`，按 Surge 规则 / 出站模式路由。接口返回 `retcode 100008` 时脚本会自动改用 `DIRECT` 重试并记住该账号（与上游逻辑一致）。
- **设备限制**：QX 配置里的 `require-devices=18784FD7C73A` 在 Surge 没有对应项，已忽略。
- **抓取通知节流**：上游每次抓到请求头都会发通知，一次打开「我的」页会命中多个接口连续弹窗；这里新账号照常通知，同一账号 1 小时内只通知一次（抓取与保存不受影响）。
- **存储键**：沿用上游 `wetalk_qx_accounts_v3`、`wetalk_qx_inviter`；通知节流时间存在 `wetalk_qx_notice_<id>`。

## 注意

- 请求抓取脚本 `requires-body=false`（账号参数在 URL query 里）；邀请码响应脚本 `requires-body=true`。
- 账号（含原始请求头）与邀请码保存在 Surge 的 `$persistentStore`。
- 仅个人自用。接口随 WeTalk App 版本变动可能失效。

## 重新生成

```bash
cd src
python3 build.py        # 输出上一级 wetalk.js，头部写入上游 SHA256 前 16 位
```

`build.py` 会检查上游是否出现未适配的 `$` 全局变量、抓取通知节流补丁能否命中，不匹配会直接报错提示。

## 校验

```bash
{ cat ../WeTalk.sgmodule; echo; echo "[Rule]"; echo "FINAL,DIRECT"; } > /tmp/wetalk-check.conf
surge-cli --check /tmp/wetalk-check.conf
```
