# Surge

自己用的 Surge 资源：**规则集**（`rules/`）和 **模块**（`modules/`），模块按用途属性分目录。

```
.
├── rules/
│   └── media/            流媒体 / 内容平台分流规则（RULE-SET 订阅的 .list）
└── modules/
    ├── media/            媒体：会员签到、任务
    ├── ads/              广告：App 广告位/竞价拦截
    ├── shopping/         购物：电商去广告、比价
    ├── tools/            工具：抓包、调试
    ├── apple/            Apple：GSA 真实 IP / Fake-IP 修复
    └── monitor/          监控：面板（含服务端采集脚本）
```

## 规则集

| 属性 | 文件 | 条数 |
|---|---|---|
| media | `rules/media/DouYin.list` | 71 |
| media | `rules/media/BiliBili.list` | 53 |
| media | `rules/media/BiliBiliIntl.list` | 11 |
| media | `rules/media/ByteDance.list` | 961 |
| apple | `rules/apple/AppleDownload.list` | 88 |
| apple | `rules/apple/AppleServices.list` | 99 |

```ini
[Rule]
RULE-SET,https://raw.githubusercontent.com/Konoha-Naruto/surge/main/rules/media/DouYin.list,抖音
RULE-SET,https://raw.githubusercontent.com/Konoha-Naruto/surge/main/rules/media/BiliBili.list,哔哩哔哩
```

来源 MetaCubeX geosite（media）与 blackmatrix7 / HotKids（apple），说明见 [rules/README.md](rules/README.md)。

Apple 两份要配对使用：**Download 在前，Services 在后**（Services 带 `apple.com` 兜底），详见 [rules/apple/README.md](rules/apple/README.md)。

## 模块

| 属性 | 模块 | 说明 |
|---|---|---|
| media | [qqmusic](modules/media/qqmusic/) | QQ音乐绿钻 / 金币 / 每日任务 / 红包雨签到，参数 `getck` 控制是否抓 Cookie |
| media | [qqmusic-tasks](modules/media/qqmusic-tasks/) | QQ音乐签到 + 金币中心全部任务（视频广告/领奖/抽奖），ZenmoFeiShi/Qx 脚本 Surge 移植；与 qqmusic 模块二选一 |
| media | [bodian-music](modules/media/bodian-music/) | 波点音乐会员标识、无损/付费专辑下载与解锁、开屏/横幅/悬浮广告与商城 Tab 移除（纯 body 改写，无参数） |
| tools | [maimemo-capture](modules/tools/maimemo-capture/) | 墨墨签到请求抓包（只记录不改包） |
| tools | [pingme-checkin](modules/tools/pingme-checkin/) | PingMe 每日签到 + 视频奖励，自动抓参（参数 `PROXY` / `CRON` / `PINGME_CAPTURE`） |
| tools | [wetalk](modules/tools/wetalk/) | WeTalk 每日签到 + 5 次视频奖励 + 邀请码回填，ZenmoFeiShi/Qx 脚本 Surge 移植 |
| tools | [camscanner](modules/tools/camscanner/) | 扫描全能王至尊会员属性 + OCR/PDF 转 Word/传真/书籍模式/积分配额解锁（Stash 覆写移植，参数 `enable` / `expiry` / `quota` / `verbose`） |
| ads | [dazhong-pingqiu](modules/ads/dazhong-pingqiu/) | 大众评球广告位/开屏/夏玩 RTB 竞价清零，所有广告接口回 `{}` |
| shopping | [jd](modules/shopping/jd/) | 京东首页/订单/物流/购物车/推荐位/工具箱去广告 + 慢慢买历史比价（Loon 插件移植） |
| ads | [google](modules/ads/google/) | Google 广告/统计域名 REJECT 50 条（doubleclick、googlesyndication、admob、analytics、firebase），纯规则 |
| ads | [x-adblock](modules/ads/x-adblock/) | X / Twitter 去广告：移除 GraphQL 时间线推广条目 + 拦截 `/1.1/promoted_content/*` 广告上报（Reukix/mitmhub 移植，纯本机 MITM） |
| apple | [gsa-real-ip](modules/apple/gsa-real-ip/) | 让 gsa.apple.com 不走 Fake-IP（always-real-ip）并直连，修复 iPadn / TestFlightKit 网络预检误判「被代理接管 / GSA 不可达」 |
| monitor | [vps](modules/monitor/vps/) | VPS CPU / 内存 / 磁盘 / 流量面板（附采集端与部署脚本） |

安装地址规律：

```
https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/<属性>/<模块>/<文件>.sgmodule
```

| 模块 | 安装地址 |
|---|---|
| QQ音乐签到 | https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/media/qqmusic/QQMusic.sgmodule |
| QQ音乐全任务签到 | https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/media/qqmusic-tasks/QQMusicTasks.sgmodule |
| 波点音乐 | https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/media/bodian-music/BodianMusic.sgmodule |
| 墨墨抓包 | https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/tools/maimemo-capture/maimemo-capture.sgmodule |
| PingMe自动签到 | https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/tools/pingme-checkin/PingMe.sgmodule |
| WeTalk每日签到 | https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/tools/wetalk/WeTalk.sgmodule |
| 扫描全能王会员 | https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/tools/camscanner/CamScanner.sgmodule |
| VPS 监控 | https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/monitor/vps/vps_monitor.sgmodule |
| 大众评球去广告 | https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/ads/dazhong-pingqiu/DazhongPingqiu.sgmodule |
| 大众评球去广告(增强版) | https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/ads/dazhong-pingqiu/DazhongPingqiu-Enhanced.sgmodule |
| 京东去广告+比价 | https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/shopping/jd/JD.sgmodule |
| Google 去广告 | https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/ads/google/Google.sgmodule |
| X / Twitter 去广告 | https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/ads/x-adblock/XAdBlock.sgmodule |
| Apple GSA 真实 IP | https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/apple/gsa-real-ip/AppleGSARealIP.sgmodule |

## 约定

- 一个模块一个文件夹，模块文件、它引用的脚本、服务端代码、文档都放一起。
- 模块内 `script-path` 写本仓库完整 raw 地址，方便统一更新。
- 全部为个人自用配置，脚本多来自社区作者（文件头已标注来源）。
