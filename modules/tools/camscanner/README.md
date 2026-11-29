# 扫描全能王（Surge）

扫描全能王 CamScanner **至尊会员 + 配额解锁**。纯响应体增量改写：不重建 JSON，只在服务器真实响应上补写会员属性与额度字段，所以不会出现「显示会员但高级功能仍走免费额度」的老问题。

上游：[your98k/Rule-Hub · CamScanner.VIP.stoverride](https://github.com/your98k/Rule-Hub/blob/main/Stash/CamScanner.VIP.stoverride)（Stash 覆写 v2.1.0，2026-11-19）。本仓库是 Surge 移植版，脚本逻辑逐行对齐上游，仅调整参数解析方式。

## 文件

| 文件 | 说明 |
|---|---|
| `CamScanner.sgmodule` | Surge 模块：1 条 `http-response` 脚本 + 2 条规则（接口域直连、QUIC 拒绝）+ 2 个 MITM 主机名 |
| `camscanner.js` | 上游脚本的 Surge 适配版（8.7 KB）：新增 `k=v` 形式的 `$argument` 解析，其余逻辑与上游一致 |

## 安装

```
https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/tools/camscanner/CamScanner.sgmodule
```

Surge → 首页 → 模块 → 安装新模块 → 粘贴 URL；装完确认 **MITM 已开、证书已信任**，然后完全退出扫描全能王再打开。

## 参数

模块 → 扫描全能王 → 参数（需 Surge iOS 5.10+ / Mac 5.6+）。

| 参数 | 默认 | 说明 |
|---|---|---|
| `enable` | `true` | 填 `false` 时脚本直接放行，用于快速回退 |
| `expiry` | `2013017600` | 会员到期 Unix 秒级时间戳（2033-10-15）。别超过 `2147483647`，否则会溢出显示成 1970 年代 |
| `quota` | `9999999` | `ocr_balance` / `pdfword_balance` / `fax_balance` / `bookmode_balance` / `points` 等统一写这个值 |
| `verbose` | `false` | 填 `true` 后可在 Surge 的脚本日志里看到每次判定（found / create / skip / ok） |

## 生效范围

| 项目 | 内容 |
|---|---|
| 命中接口 | `https://api.intsig.net/purchase/cs/query_property`、`https://api-cs.intsig.net/purchase/cs/query_property` |
| 会员字段 | `vip_type` → `vip`、`svip` / `is_super_vip` / `pc_vip` / `group1_paid` / `group2_paid` → `1`、`expiry` → 参数值、`grade` → `1`、`auto_renewal` → `false` |
| 配额字段 | `ocr_balance`、`login_ocr_balance`、`no_login_ocr_balance`、`pdfword_balance`、`bookmode_balance`、`fax_balance`、`points`、`trans_count`、`upload_pdf`、`patting_count`、`excel_count`、`watermarks_count`、`greetcard`、`profile_card_count` |
| 开关字段 | `removead`、`watchad_vip`、`CamScanner_Pdfword`、`CamScanner_Erase`、`CamScanner_CertMode`、`CamScanner_AIImageFilter` 等 18 项置 `1` |
| 规则 | `intsig.net` 整域 `DIRECT`（接口必须直连才能拿到可改的 body）；`intsig.net` 的 QUIC 流量 `REJECT`（QUIC 不过 HTTP 引擎，脚本会失效） |

会员节点不认死键名：按结构依次找 `*vip_property`、`cs_vip`、含 `vip_type`/`expiry` 的对象，支持会员属性被二次编码成 JSON 字符串的形态；`data` 层缺失或为空时会补建 `data.psnl_vip_property` 并把根上的会员节点搬进 `data`。业务码 `ret != 0` 的响应原样放行，不会把报错改成成功。

## 与 Stash 原版的差异

1. **参数格式**：Stash 用 `${args.x|json}` 模板拼 JSON；Surge 模块参数表只能纯文本替换，脚本改成同时接受 `{"enable":true,...}` 和 `enable=true,expiry=...,quota=...,verbose=...`，模块里用的是后者。
2. **`no-track` 标志**：Stash 的 QUIC 拒绝规则带 `no-track`，Surge 规则没有这个参数（未知参数会被忽略），已省略。
3. 其余（节点查找、补字段、配额类型保持、清理 `content-length` 等实体头）与上游一致。

## 注意

- 只改 `query_property` 这一个接口的响应；扫描全能王改接口或换字段名时，改 `camscanner.js` 里的字段表即可，不用碰模块。
- 需要 Surge 的 HTTP 引擎看到明文响应：MITM 证书没装 / 没信任 / App 走了 QUIC，都会表现为「没反应」。
- 这是客户端侧改写，服务端仍会校验真实会员权益的接口（如云端 OCR 计费）不受影响，重活可能在服务端被拒。
