# QQ音乐 签到与全部金币任务（Surge）

QQ音乐 **签到 + 金币中心全部任务**（含视频广告任务、领奖、每日抽奖），移植自
[ZenmoFeiShi/Qx · qqmusic](https://github.com/ZenmoFeiShi/Qx)。

原脚本是 Quantumult X 的 `script-request-body` + `task_local`，这里加了一层 Surge
兼容层（`$prefs` / `$task.fetch` / `$notify` → `$persistentStore` / `$httpClient` /
`$notification`），业务逻辑保持上游原样。

## 文件

| 文件 | 说明 |
|---|---|
| `QQMusicTasks.sgmodule` | Surge 模块（2 条请求脚本 + 1 条 cron + MITM） |
| `qqmusic.js` | 构建产物：上游源码 + Surge 兼容层，**不要手改** |
| `src/build.py` | 拉上游最新 `qqmusic.js`，套兼容层，输出上一级 |

## 安装

```
https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/media/qqmusic-tasks/QQMusicTasks.sgmodule
```

Surge → 模块 → 从 URL 安装。

## 使用步骤

1. 安装模块，确认 MITM 生效（模块自带 `u6.y.qq.com` 和 `tmead.y.qq.com`）。
2. 打开 QQ音乐 →「金币中心 → 每日签到」页面一次，抓取登录态（`uin` / `qm_keyst` / `refresh_key`）；成功会收到 `✅ 登录态抓取成功` 通知（通知做了 1 小时节流，不会重复刷屏）。
3. 打开一次**视频任务**页，让脚本抓取广告请求模板（否则视频广告任务会报「缺少广告模板」）；成功会收到 `✅ 广告模板抓取成功` 通知。
4. 之后保持代理运行即可，cron 每 10 分钟唤醒一次；脚本内部有 25 分钟冷却锁，实际约 30 分钟跑一轮。

## 与现有 QQMusic 模块的冲突

本模块的 `GetSignInSummary` 抓取规则与 `modules/media/qqmusic/QQMusic.sgmodule`
（MaYIHEI 版）的 `GetSignInSummary` 规则重叠。Surge 对同一个请求**只执行第一条命中的
http-request 脚本**，两个模块同时启用会导致只有一个能抓到登录态。

**不要同时启用两个 QQMusic 模块**：用本模块时请先停用旧的 `QQMusic.sgmodule`，反之亦然。

## 定时任务

| 任务 | cron | 说明 |
|---|---|---|
| QQ音乐金币-定时任务 | `*/10 * * * *` | 10 分钟唤醒一次；脚本内有 25 分钟锁，实际约 30 分钟执行一轮；`timeout=1200`，`wake-system=true` |

> 原 QX 配置是每 5 分钟触发一次、25 分钟互斥。Surge 官方说明 cron 每小时超过 10 次会触发
> 耗电提醒，所以这里改成每 10 分钟一次，配合脚本内置锁效果基本一致。

## 注意

- **不要给请求脚本加 `max-size=0`**，Surge 里 `max-size=0` 代表请求体上限 0 字节，会导致
  抓包脚本拿不到 body。
- 请求脚本需要 `requires-body=true`，否则 `$request.body` 不存在，无法解析登录态。
- 登录态、广告模板、日志都保存在 Surge 的 `$persistentStore`（键名沿用上游的 `qqmusic_qx_*`）。
- 仅个人自用。接口随 QQ 音乐 App 版本变动可能失效。

## 重新生成

```bash
cd src
python3 build.py        # 输出上一级 qqmusic.js，头部写入上游 SHA256 前 16 位
```

`build.py` 会检查上游是否出现未适配的 `$` 全局变量，若上游新增了 QX API 会直接报错提示。

## 校验

```bash
{ cat ../QQMusicTasks.sgmodule; echo; echo "[Rule]"; echo "FINAL,DIRECT"; } > /tmp/qqtasks-check.conf
surge-cli --check /tmp/qqtasks-check.conf
```
