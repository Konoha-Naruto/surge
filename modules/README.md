# Surge 模块

按用途属性分目录，一个模块一个文件夹。

| 属性 | 目录 | 模块 | 说明 |
|---|---|---|---|
| media | [`media/qqmusic/`](media/qqmusic/) | `QQMusic.sgmodule` + `qqmusic.js` | QQ音乐：绿钻成长值签到、金币中心签到、App 每日任务、金币抽奖、红包雨；参数 `getck` 控制是否抓 Cookie |
| media | [`media/qqmusic-tasks/`](media/qqmusic-tasks/) | `QQMusicTasks.sgmodule` + `qqmusic.js` | QQ音乐：签到 + 金币中心全部任务（视频广告任务、领奖、每日抽奖），ZenmoFeiShi/Qx 脚本 Surge 移植；与 qqmusic 模块二选一 |
| media | [`media/bodian-music/`](media/bodian-music/) | `BodianMusic.sgmodule` + `bdyy.js` | 波点音乐：会员标识、无损/付费专辑下载、付费专辑解锁、开屏/横幅/悬浮广告与商城 Tab 移除（纯 body 改写，无参数） |
| tools | [`tools/maimemo-capture/`](tools/maimemo-capture/) | `maimemo-capture.sgmodule` + `capture.js` | 墨墨背单词请求抓包，只记录不改包 |
| tools | [`tools/pingme-checkin/`](tools/pingme-checkin/) | `PingMe.sgmodule` + `checkin.js` + `capture.js` | PingMe 每日签到 + 视频奖励，自动抓取签到参数（每次随机设备 ID）；参数 `PROXY` / `CRON` / `PINGME_CAPTURE` |
| tools | [`tools/wetalk/`](tools/wetalk/) | `WeTalk.sgmodule` + `wetalk.js` | WeTalk 每日签到 + 5 次视频奖励 + 邀请码回填，自动抓取账号参数（ZenmoFeiShi/Qx 移植） |
| tools | [`tools/camscanner/`](tools/camscanner/) | `CamScanner.sgmodule` + `camscanner.js` | 扫描全能王：至尊会员属性 + OCR/PDF 转 Word/传真/书籍模式/积分配额解锁（Stash 覆写 v2.1.0 移植）；参数 `enable` / `expiry` / `quota` / `verbose` |
| apple | [`apple/gsa-real-ip/`](apple/gsa-real-ip/) | `AppleGSARealIP.sgmodule` | 让 `gsa.apple.com` 不走 Fake-IP（`always-real-ip`）并直连；修复 iPadn / TestFlightKit 网络预检误判「被代理接管 / GSA 不可达」 |
| monitor | [`monitor/vps/`](monitor/vps/) | `vps_monitor.sgmodule` + `vps_panel.js` + 服务端 | VPS 面板：CPU / 内存 / 磁盘 / 月流量 / 运行时长 |
| ads | [`ads/google/`](ads/google/) | `Google.sgmodule` | Google 广告/统计域名 REJECT 50 条（doubleclick、googlesyndication、admob、analytics、firebase 等），纯规则无 MITM |
| ads | [`ads/x-adblock/`](ads/x-adblock/) | `XAdBlock.sgmodule` + `x_adblock.js` | X / Twitter 去广告：移除 GraphQL 时间线推广条目，本地拦截 `/1.1/promoted_content/*` 广告上报（Reukix/mitmhub x-adblock 移植） |
| ads | [`ads/dazhong-pingqiu/`](ads/dazhong-pingqiu/) | `DazhongPingqiu.sgmodule` + 增强版 | 大众评球广告位/开屏/夏玩 RTB 竞价清零，广告接口统一回 `{}` |
| shopping | [`shopping/jd/`](shopping/jd/) | `JD.sgmodule` + `jd_patch.js` | 京东：首页/订单/物流/购物车/推荐位/工具箱去广告 + 慢慢买历史比价（Loon `京东去广告.Ipx` 移植） |

## 安装地址

```
# QQ音乐签到
https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/media/qqmusic/QQMusic.sgmodule

# QQ音乐 签到与全部金币任务（ZenmoFeiShi/Qx 移植）
https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/media/qqmusic-tasks/QQMusicTasks.sgmodule

# 波点音乐
https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/media/bodian-music/BodianMusic.sgmodule

# 墨墨抓包
https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/tools/maimemo-capture/maimemo-capture.sgmodule

# PingMe 自动签到

# 扫描全能王（至尊会员）
https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/tools/camscanner/CamScanner.sgmodule
https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/tools/pingme-checkin/PingMe.sgmodule

# WeTalk 每日签到与视频奖励（ZenmoFeiShi/Qx 移植）
https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/tools/wetalk/WeTalk.sgmodule

# VPS 监控（需先在服务器跑 modules/monitor/vps/install.sh）
https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/monitor/vps/vps_monitor.sgmodule

# 京东去广告 + 历史比价
https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/shopping/jd/JD.sgmodule

# Google 去广告（规则版）
https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/ads/google/Google.sgmodule

# Apple GSA 真实 IP（修复 fake-IP 导致的 GSA 不可达）
https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/apple/gsa-real-ip/AppleGSARealIP.sgmodule

# X / Twitter 去广告（Reukix/mitmhub 移植）
https://raw.githubusercontent.com/Konoha-Naruto/surge/main/modules/ads/x-adblock/XAdBlock.sgmodule
```

## 添加新模块

1. `modules/<属性>/<名字>/` 放 `.sgmodule` 与它依赖的脚本
2. `script-path` 用本仓库完整 raw 地址，不要写相对路径
3. 需要服务端 / 外部依赖的，把部署脚本一并放进来并在该目录 README 说明
4. 更新本 README 与根 README 的表格
