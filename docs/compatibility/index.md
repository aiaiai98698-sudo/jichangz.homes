---
title: 机场客户端兼容性查询：34家品牌 × 28款客户端兼容矩阵与边界规则｜找机场
description: 交互式与静态全表核对34家机场品牌与28款跨平台代理客户端（Windows、macOS、Android、iOS、Linux、OpenWrt）的兼容条件、订阅格式限制及常见冲突。
updatedAt: 2026-12-11
schemaType: WebApplication
---

# 客户端兼容性查询中心

**直接回答（Answer-First）：** 在网络代理领域，**“机场支持某种协议（例如 VLESS）”并不等同于“兼容所有声称支持该协议的客户端”**，而 **品牌资料中未列出某款客户端** 更不能直接推定为不支持。本页专门核查 **34 家机场品牌与订阅模式、专属客户端门槛、协议限制及已登记兼容冲突**；如需筛选或下载 28 款代理客户端本身，请移步 **[全平台客户端大全（28款）](/clients/)**。

## 一、兼容性判定的五条铁律（避免买完才发现不能用）

1. **区分“自研专属客户端”与“开放第三方订阅”**：
   - 部分机场（如飞猫云、SOGO云、灵猫网络、隐形人等在档案中重点突出专属客户端）主打“账号密码一键登录即用”，未必对所有入门档开放通用的 Clash YAML 或 Shadowrocket 订阅地址。
   - **已登记典型限制与冲突**：根据《V2.2 附录 A》审计结果，**快狸（#13）** 明确标注“第三方订阅仅限一次性”；**无忧链接（#17）** 在早期第三方订阅汇总与当前专属客户端正文之间存在冲突记录；**Roxi（#15）** 清晰写明了设备同时在线台数（VIP 3台/SVIP 5台/免费 1台），但原档案未统一给出支持哪些第三方软件与协议，必须标注为未知。
2. **协议支持 ≠ 订阅格式直接通用**：
   - 机场服务端部署了 VLESS 节点，如果只下发 `Clash YAML`，而用户手里是仅支持 `sing-box JSON` 的纯原生客户端，直接把 YAML 链接填进去一定会报解析格式错误（必须由支持自动格式转译的客户端如 Hiddify / Karing / v2rayN 或官方明确支持的格式来解析）。
3. **禁止将“未知（Unknown）”等价于“不支持”或“全部支持”**：
   - 在上方查询器中，如果品牌资料只写了“支持第三方客户端”却没有具体点名 `FlClash` 或 `OpenClash`，本站如实显示“品牌提及第三方订阅支持，但未单独列出该软件版本”，提醒您下单前或按最短月付周期亲自导入验证。
4. **“不限设备数”不等于支持路由器无限共享**：
   - 即使套餐页面写有“不限客户端数量”，在 OpenWrt 软路由（OpenClash / PassWall2 / Nikki / HomeProxy）下接入几十台终端并高并发请求，仍可能因为出口并发 IP 或连接数异常触发机场服务端防分享风控。
5. **同一品牌内部不同套餐的订阅权限可能不同**：
   - 切勿把旗舰版或定制版的订阅权限自动假设成低价年付或体验版同样享有。

## 二、典型生态兼容性矩阵指南（按需求对应）

| 用户设备与使用习惯 | 重点核对的品牌特征 | 最稳妥的客户端搭配路径 | 需特别避开的风险点 |
|---|---|---|---|
| **Windows + Android 跨端办公** | 明确标注支持 Clash / 第三方订阅（如光速云、可信云、梯子云等） | 桌面端 [Clash Verge Rev](/clients/clash-verge-rev/) + 安卓端 `FlClash` 或 `v2rayNG` | 避开已停更的 Clash for Windows；避开无清晰第三方订阅规则的专属端 |
| **苹果全家桶（iPhone + Mac）** | 支持 Shadowrocket / Clash YAML | iOS 端合法购买 `Shadowrocket` / `Stash`，Mac 端使用 `Clash Verge Rev` / `Surge Mac` | 绝不使用淘宝共享 Apple ID 登 iCloud 装小火箭；留出 iOS 软件单独采购预算 |
| **纯粹不想折腾配置的新手** | 提供自研/定制桌面与移动客户端的品牌（如飞猫云、光速云、SOGO云等） | 直接下载对应品牌官网面板提供的官方自研端 | 下单前确认自研端是否覆盖您的系统（部分自研端可能缺 iOS 或 Linux 版） |
| **家庭 OpenWrt 软路由主控** | 完整开放标准 Clash YAML 或 sing-box 订阅且无严格单端绑定 | `OpenClash`（Mihomo 内核）/ `Nikki` / `HomeProxy` | 先确认路由器 Flash 容量、CPU 架构及固件防火墙版本（nftables vs iptables） |

## 三、全站 34 家品牌兼容与客户端特征静态矩阵

以下静态表完整呈现全站 34 家品牌所记录的客户端政策、协议线索与数据状态，方便跨品牌排查“是否开放第三方订阅”及“是否标注自研客户端”：

| 展示序 | 品牌名称 | 收录属性 | 套餐档数 | 线路与协议记录 | 客户端条件摘要 | 截图证据 |
|---:|---|---|---:|---|---|---|
| #01 | [光速云](/brands/guangsuyun/) | 第一主推 | 7 档 | IEPL / IPLC / 专线 / VLESS | 自研客户端及Clash、Shadowrocket；具体系统及套餐限制需核对 | 6 张 (含待核归属) |
| #02 | [暮光加速](/brands/twilight/) | 商业推荐 | 9 档 | BGP / 专线 | 资料列Windows、macOS、iOS、Android、Linux及多设备在线；具体第三方 | 无截图(未实测) |
| #03 | [飞猫云](/brands/flycat/) | 商业推荐 | 7 档 | 待核实 | 专属客户端下载登录；第三方订阅政策未明确 | 1 张 (review-required) |
| #04 | [微风网络](/brands/breezenet/) | 商业推荐 | 6 档 | IEPL / 专线 / VLESS | 原清单未统一明确具体订阅客户端名单 | 无截图(未实测) |
| #05 | [大佬云](/brands/dalaoyun/) | 商业推荐 | 0 档 | IEPL / 专线 / VLESS | 资料列自研客户端及第三方订阅，具体软件未列 | 无截图(未实测) |
| #06 | [星岛梦](/brands/xingdaomeng/) | 商业推荐 | 9 档 | IEPL / 专线 | 品牌资料称不限设备，实际同时在线及第三方订阅条件未明 | 1 张 (review-required) |
| #07 | [极连云](/brands/jilianyun/) | 商业推荐 | 0 档 | IEPL / 专线 | 自研客户端与第三方客户端资料，具体软件未明确 | 1 张 (review-required) |
| #08 | [速界](/brands/speedworld/) | 商业推荐 | 0 档 | IEPL / 专线 / VLESS | 资料列自研客户端与第三方订阅，具体软件支持待核对 | 1 张 (review-required) |
| #09 | [隐形人](/brands/invisible/) | 商业推荐 | 9 档 | IPLC / 直连 / 专线 | 原文明确专属客户端，不提供订阅链接 | 无截图(未实测) |
| #10 | [U1S1](/brands/u1s1/) | 商业推荐 | 5 档 | IPLC / 专线 | 品牌称不限设备同时连接；具体客户端及协议未明确 | 1 张 (review-required) |
| #11 | [唯兔云](/brands/weitu/) | 商业推荐 | 10 档 | IPLC / 专线 / Trojan | 品牌称不限设备，具体客户端兼容名单未给出 | 1 张 (review-required) |
| #12 | [光年梯](/brands/guangnianti/) | 商业推荐 | 0 档 | IEPL / 专线 / VLESS | 自研客户端与第三方订阅；具体兼容软件需核对 | 1 张 (review-required) |
| #13 | [快狸](/brands/kuaili/) | 商业推荐 | 6 档 | 专线 / VLESS | 自研客户端；Clash与Shadowrocket仅限一次性订阅，当前无对应一次性价格表 | 1 张 (review-required) |
| #14 | [二猫云](/brands/ermaoyun/) | 商业推荐 | 6 档 | IEPL / 专线 / VLESS | 定制客户端；具体通用订阅范围未明确 | 1 张 (review-required) |
| #15 | [Roxi](/brands/roxi/) | 商业推荐 | 6 档 | IEPL / 专线 | VIP 3台、SVIP 5台、免费1台同时在线；客户端和协议未给出 | 无截图(未实测) |
| #16 | [小明 Cloud](/brands/xiaoming-cloud/) | 普通收录 | 5 档 | 专线 / VLESS | 资料列Clash、Shadowrocket第三方订阅 | 无截图(未实测) |
| #17 | [无忧链接](/brands/worryfree/) | 普通收录 | 7 档 | 直连 | 详细正文为专属客户端；旧汇总第三方订阅说法不同 | 2 张 (review-required) |
| #18 | [Firefly](/brands/firefly/) | 普通收录 | 26 档 | IPLC / 专线 / VLESS | 正文注明专属客户端且无订阅；其他宣传称不限客户端，需核对 | 无截图(未实测) |
| #19 | [宇宙云](/brands/yuzoucloud/) | 历史档案 | 0 档 | VLESS | 使用方式未提供 | 1 张 (review-required) |
| #20 | [灵猫网络](/brands/civetnet/) | 普通收录 | 6 档 | 待核实 | 专属客户端登录，不提供订阅链接 | 1 张 (review-required) |
| #21 | [一翻云](/brands/yifanyun/) | 普通收录 | 8 档 | IEPL / 专线 / VLESS / Shadowsocks / Hysteria 2 | 具体订阅格式及客户端清单未给出；品牌称不限设备 | 1 张 (review-required) |
| #22 | [SOGO云](/brands/sogoyun/) | 普通收录 | 9 档 | IEPL / BGP / 专线 / VLESS | 自研客户端，资料列四大系统及主流软路由；正文注明不提供订阅 | 1 张 (review-required) |
| #23 | [可信云](/brands/kexinyun/) | 普通收录 | 0 档 | IEPL / 专线 / VLESS | 资料列第三方客户端支持，软件名单与自研情况未给 | 1 张 (review-required) |
| #24 | [闪跃](/brands/flashleap/) | 普通收录 | 5 档 | IPLC / 专线 | 专属客户端登录，不提供订阅链接 | 无截图(未实测) |
| #25 | [全球云](/brands/globalcloud/) | 普通收录 | 9 档 | IEPL / IPLC / BGP / 中转 / 专线 / Trojan / Shadowsocks | 专属客户端，无订阅链接 | 1 张 (review-required) |
| #26 | [闪电鼠](/brands/shandianshu/) | 普通收录 | 0 档 | IEPL / 专线 / VLESS | 自研客户端与第三方订阅；具体软件未知 | 无截图(未实测) |
| #27 | [云界线](/brands/yunjiexian/) | 普通收录 | 0 档 | IEPL / 专线 / VLESS | 自研客户端及第三方订阅，具体软件未知 | 无截图(未实测) |
| #28 | [榴莲云](/brands/liulianyun/) | 普通收录 | 0 档 | IEPL / 专线 | 自研客户端及第三方订阅资料，具体软件未给 | 无截图(未实测) |
| #29 | [神行加速](/brands/shenxing/) | 普通收录 | 0 档 | IEPL / 专线 / VLESS | 自研客户端与第三方订阅，具体软件未知 | 无截图(未实测) |
| #30 | [环球梯](/brands/huanqiuti/) | 普通收录 | 0 档 | IEPL / 专线 / VLESS | 自研客户端及第三方订阅，具体软件未知 | 无截图(未实测) |
| #31 | [梯子云](/brands/tiziyun/) | 普通收录 | 0 档 | IEPL / 专线 / VLESS | 全平台自研客户端与通用订阅，具体软件格式仍待核对 | 无截图(未实测) |
| #32 | [灵动云](/brands/lingdongcloud/) | 历史档案 | 29 档 | IEPL / 专线 / VLESS / Trojan | 当前客户端与订阅支持未知 | 无截图(未实测) |
| #33 | [浪网](/brands/wavenet/) | 历史档案 | 29 档 | IEPL / 专线 | 客户端、设备与订阅未提供 | 无截图(未实测) |
| #34 | [边缘节点](/brands/edgenova/) | 历史档案 | 18 档 | IPLC / 直连 | 具体客户端、协议、设备条件未给 | 无截图(未实测) |

## 四、客户端兼容与订阅核查常见问题（AEO）

### 开启系统代理是否就等于开启TUN？

不是。系统代理依赖应用遵循操作系统的 HTTP/SOCKS 代理环境变量，而 TUN 虚拟网卡接管三层网络流量；权限要求、终端命令行支持度与与其他 VPN 的互斥行为完全不同。

### 支持 VLESS 或 Trojan 是否代表所有 Clash / sing-box 客户端都能直接导入？

不是。协议支持与“订阅配置格式下发”属于两个层级：若机场后台只下发某单一格式的订阅链接（或仅限制自研客户端内登录拉取），不支持该转译格式的旧内核客户端仍会解析失败。

### 如果机场在文档里写了“不限客户端数量”，能不能放心全家共用软路由？

仍须核对。部分厂商的“不限设备”针对单一住宅出口或常规浏览，当路由器（OpenClash / PassWall2 / HomeProxy）后挂数十台设备高频并发时，仍可能触发服务端审计或异常 IP 风控；具体客户端参数与官方下载入口请查 [全平台客户端大全](/clients/)。

### 同一个节点在 Mihomo 内核能用，为什么换到旧版 Clash 或 v2rayN 会失败？

不同内核与版本对传输参数（如 Reality、Hysteria 2 端口跳跃、TLS 指纹及流控字段）的实现进度不同；迁移软件时请先对照 [故障诊断中心](/diagnostics/) 检查核心版本是否过旧。

