# QQ音乐 签到与全部金币任务（Surge）

QQ音乐 **签到 + 金币领奖**，移植自
[ZenmoFeiShi/Qx · qqmusic](https://github.com/ZenmoFeiShi/Qx)（当前适配上游 v2.0.0）。

原脚本是 Quantumult X 的 `script-request-body` + `task_local`，这里加了一层 Surge
兼容层（`$prefs` / `$task.fetch` / `$notify` → `$persistentStore` / `$httpClient` /
`$notification`），业务逻辑保持上游原样。

> 上游 v2.0.0 起改为「签到与金币领奖」：任务本身需在 QQ 音乐客户端完成，脚本只领取已可领的奖励；
> 原先的视频广告模板抓取（`tmead.y.qq.com/maproxy/getInfo`）已被上游移除。

## 文件

| 文件 | 说明 |
|---|---|
| `QQMusicTasks.sgmodule` | Surge 模块（1 条抓取脚本 + 1 条 cron + MITM） |
| `qqmusic.js` | 构建产物：上游源码 + Surge 兼容层，**不要手改** |
| `src/build.py` | 拉上游最新 `qqmusic.js`，套兼容层，输出上一级 |

## 安装

```
https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/media/qqmusic-tasks/QQMusicTasks.sgmodule
```

Surge → 模块 → 从 URL 安装。

## 更新

上游更新后：

```bash
cd src
python3 build.py        # 拉最新上游并重建 ../qqmusic.js
```

然后把 `qqmusic.js`、`src/build.py`、`QQMusicTasks.sgmodule`（若抓取规则有变）推送到本仓库，
再在 Surge 里更新模块 / 刷新外部资源即可。`build.py` 会校验上游使用的 `$` 全局变量和抓取代码段，
如果上游结构变化导致补丁无法注入，会直接报错提示。

## 使用步骤

1. 安装模块，确认 MITM 生效（模块自带 `u6.y.qq.com`）。
2. 打开 QQ音乐 →「金币中心 → 每日签到」页面一次，抓取登录态（`uin` / `qm_keyst` / `refresh_key`）；成功会收到 `✅ 登录态抓取成功` 通知（通知做了 1 小时节流，不会重复刷屏）。
3. 之后保持代理运行即可，cron 每 10 分钟唤醒一次；脚本每轮最多运行约 50 秒（上游限制），未处理完的任务会留到下一轮继续。

## 与现有 QQMusic 模块的冲突

本模块的 `GetSignInSummary` 抓取规则与 `modules/media/qqmusic/QQMusic.sgmodule`
（MaYIHEI 版）的 `GetSignInSummary` 规则重叠。Surge 对同一个请求**只执行第一条命中的
http-request 脚本**，两个模块同时启用会导致只有一个能抓到登录态。

**不要同时启用两个 QQMusic 模块**：用本模块时请先停用旧的 `QQMusic.sgmodule`，反之亦然。

## 定时任务

| 任务 | cron | 说明 |
|---|---|---|
| QQ音乐金币-定时任务 | `*/10 * * * *` | 10 分钟唤醒一次；`timeout=1200`，`wake-system=true`；脚本内部有 50 秒时间预算和运行锁 |

## 注意

- **不要给请求脚本加 `max-size=0`**，Surge 里 `max-size=0` 代表请求体上限 0 字节，会导致
  抓包脚本拿不到 body。
- 请求脚本需要 `requires-body=true`，否则 `$request.body` 不存在，无法解析登录态。
- 登录态、日志保存在 Surge 的 `$persistentStore`（键名沿用上游的 `qqmusic_qx_*`）。
- 仅个人自用。接口随 QQ 音乐 App 版本变动可能失效。

## 校验

```bash
{ cat ../QQMusicTasks.sgmodule; echo; echo "[Rule]"; echo "FINAL,DIRECT"; } > /tmp/qqtasks-check.conf
surge-cli --check /tmp/qqtasks-check.conf
```
