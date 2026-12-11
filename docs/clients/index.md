---
title: 机场代理客户端大全（28款）：Windows、Mac、Android、iOS、Linux与OpenWrt全解析｜找机场
description: 完整导入28款主流第三方网络代理客户端档案（V2.0），按六大操作系统分类拆解安装核查要件、Mihomo/Xray/sing-box内核区别、App Store付费边界及官方安全来源。
updatedAt: 2026-12-11
schemaType: CollectionPage
---

# 全平台机场代理客户端大全（28 款实体档案与兼容查询）

**直接回答（Answer-First）：** 第三方代理客户端（如 Clash Verge Rev、v2rayN、Shadowrocket、Stash、FlClash、Hiddify）本质上是**本地配置解析与流量分流软件，自身不包含任何境外网络节点**。同样，购买机场订阅通常不包含 App Store 付费客户端（如 Shadowrocket、Stash、Quantumult X、Surge）的软件购买授权，两者须分开核对费用与兼容条件。

<ClientsDirectory />

## 一、必须分清的四个技术层级（客户端 ≠ 内核 ≠ 协议 ≠ 机场）

很多用户排错失败的根源在于混淆了以下四个独立实体：
1. **代理协议（Protocol）**：如 `Shadowsocks`、`Trojan`、`VMess`、`VLESS`、`Hysteria 2`。它定义了网络数据包如何加密传输。
2. **网络内核（Core）**：如 `Mihomo (Clash.Meta)`、`Xray-core`、`sing-box`。它是真正负责加解密、握手与规则分流的核心引擎。例如**原版已停更的 Clash Premium 内核不支持 VLESS 与 Hysteria 2**，只有切换到 Mihomo、Xray 或 sing-box 内核才能运行。
3. **图形客户端（GUI Client）**：如 [Clash Verge Rev](/clients/clash-verge-rev/)、FlClash、v2rayN、Shadowrocket。它是包裹在内核外面的可视化窗口、托盘菜单与订阅管理器。
4. **机场订阅服务（Provider）**：负责在云端提供服务器节点并下发包含协议参数与规则模板的订阅链接（如 Clash YAML、sing-box JSON 或 Base64 URI）。

## 二、28 款全收录代理客户端静态完整档案表

以下静态表保留了《通用机场代理客户端大全 V2.0》中的全部 28 款独立实体（跨平台软件合并去重，Surge iOS/Mac 与 sing-box 各端图形客户端按平台分立登记，官方入口核对日期 `2026-12-09`）：

| 序号 | 客户端名称 | 支持系统 | 核心内核线索 | 研究方向与定位 | 官方入口 |
|---:|---|---|---|---|---|
| 01 | Clash Verge Rev | Windows / macOS / Linux | Mihomo | Mihomo、Clash YAML、系统代理与TUN | [官方项目/商店](https://github.com/clash-verge-rev/clash-verge-rev) |
| 02 | v2rayN | Windows / macOS / Linux | Xray / sing-box | 多核心、节点管理与配置格式 | [官方项目/商店](https://github.com/2dust/v2rayN) |
| 03 | FlClash | Windows / Android / macOS / Linux | Mihomo | 跨平台规则管理与Clash配置 | [官方项目/商店](https://github.com/concord-net/FlClash) |
| 04 | Clash Nyanpasu | Windows / macOS / Linux | 官方内置/依版本 | 桌面配置增强、内核与迁移 | [官方项目/商店](https://github.com/LibNyanpasu/clash-nyanpasu) |
| 05 | Hiddify | Windows / Android / iOS/iPadOS / macOS / Linux | Xray / sing-box | 跨平台多协议及配置导入 | [官方项目/商店](https://github.com/hiddify/hiddify-app) |
| 06 | Karing | Windows / Android / iOS/iPadOS / macOS / Linux | sing-box | 多订阅、路由规则与sing-box生态 | [官方项目/商店](https://github.com/KaringX/karing) |
| 07 | Clash Mi | Windows / Android / iOS/iPadOS / macOS / Linux | Mihomo | 跨平台Mihomo与YAML配置 | [官方项目/商店](https://github.com/KaringX/clashmi) |
| 08 | Clash Party | Windows / Linux | 官方内置/依版本 | 项目更名、配置迁移及覆写 | [官方项目/商店](https://github.com/mihomo-party-org/clash-party) |
| 09 | v2rayNG | Android | Xray | Android节点管理、Xray与v2fly | [官方项目/商店](https://github.com/2dust/v2rayNG) |
| 10 | Clash Meta for Android | Android | 官方内置/依版本 | Android规则配置、VPN权限及订阅 | [官方项目/商店](https://github.com/MetaCubeX/ClashMetaForAndroid) |
| 11 | NekoBox for Android | Android | 官方内置/依版本 | 历史客户端、维护归档及迁移 | [官方项目/商店](https://github.com/MatsuriDayo/NekoBoxForAndroid) |
| 12 | sing-box for Android | Android | sing-box | 官方图形客户端与原生配置 | [官方项目/商店](https://sing-box.sagernet.org/clients/) |
| 13 | Shadowrocket | iOS/iPadOS | 官方内置/依版本 | Apple设备规则代理、订阅及购买条件 | [官方项目/商店](https://apps.apple.com/us/app/shadowrocket/id932747118) |
| 14 | Stash | iOS/iPadOS | 官方内置/依版本 | Clash风格规则、策略组与覆写 | [官方项目/商店](https://apps.apple.com/us/app/stash-rule-based-proxy/id1596063349) |
| 15 | Quantumult X | iOS/iPadOS | 官方内置/依版本 | 规则、请求重写、脚本与DNS | [官方项目/商店](https://apps.apple.com/us/app/quantumult-x/id1443988620) |
| 16 | Surge 5 | iOS/iPadOS | 官方内置/依版本 | 移动端网络诊断、规则与授权 | [官方项目/商店](https://apps.apple.com/us/app/surge-5/id1442620678) |
| 17 | sing-box for iOS | iOS/iPadOS | 官方内置/依版本 | Apple官方客户端、配置及分发状态 | [官方项目/商店](https://sing-box.sagernet.org/clients/apple/) |
| 18 | Streisand | iOS/iPadOS | Trojan | 多协议节点及Apple端版本条件 | [官方项目/商店](https://apps.apple.com/us/app/streisand/id6450534064) |
| 19 | Potatso | iOS/iPadOS | Mihomo | 协议兼容、产品变化及软件付费 | [官方项目/商店](https://apps.apple.com/us/app/potatso/id1239860606) |
| 20 | OneClick | iOS/iPadOS | Shadowsocks / Trojan | 轻量客户端与软件身份辨别 | [官方项目/商店](https://apps.apple.com/us/app/oneclick-safe-easy-fast/id1545555197) |
| 21 | Surge Mac | macOS | 官方内置/依版本 | 桌面网络调试、授权及版本迁移 | [官方项目/商店](https://nssurge.com/support/mac/release-notes/) |
| 22 | sing-box for macOS | macOS | 官方内置/依版本 | Apple原生配置与独立安装包 | [官方项目/商店](https://sing-box.sagernet.org/clients/apple/) |
| 23 | v2rayA | Linux / Windows / macOS | Xray | Web管理、Linux主机及透明代理 | [官方项目/商店](https://github.com/v2rayA/v2rayA) |
| 24 | sing-box for Desktop | Windows | 官方内置/依版本 | 官方桌面客户端与核心程序区分 | [官方项目/商店](https://sing-box.sagernet.org/clients/) |
| 25 | OpenClash | OpenWrt | Mihomo | 路由器规则代理与依赖核查 | [官方项目/商店](https://github.com/vernesong/OpenClash) |
| 26 | PassWall2 | OpenWrt | Xray / sing-box | LuCI、多核心及访问控制 | [官方项目/商店](https://github.com/Openwrt-Passwall/openwrt-passwall2) |
| 27 | Nikki | OpenWrt | Mihomo | Mihomo透明代理与固件前置条件 | [官方项目/商店](https://github.com/nikkinikki-org/OpenWrt-nikki) |
| 28 | HomeProxy | OpenWrt | sing-box | sing-box路由代理、固件与架构 | [官方项目/商店](https://github.com/immortalwrt/homeproxy) |

## 三、六大操作系统安装前核查与避坑指南

### 1. Windows 平台（代表：Clash Verge Rev、v2rayN、FlClash、Clash Nyanpasu、Clash Party、Hiddify、Karing、Clash Mi）
- **核心核查**：确认系统版本（Windows 10/11）与 CPU 架构（主流为 `x64`，部分骁龙笔记本为 `ARM64`）。
- **常见大坑**：切勿再从网盘或陌生站点下载早已归档停更的旧版 `Clash for Windows`，它不仅无法兼容现代机场广泛采用的 VLESS / Hysteria 2 协议，还存在严重的历史安全风险。请从 GitHub 官方 Releases 选择基于 Mihomo 内核的 [Clash Verge Rev](/clients/clash-verge-rev/) 或多核心的 `v2rayN`。

### 2. macOS 平台（代表：Clash Verge Rev、Surge Mac、sing-box for macOS、FlClash、Hiddify、Karing、v2rayN）
- **核心核查**：区分 Apple Silicon（M1/M2/M3/M4 芯片选 `arm64`）与 Intel 芯片（`x86_64`）或 Universal 通用 DMG 包。
- **权限要点**：首次启动未上架 Mac App Store 的开源客户端若被 Gatekeeper 拦截，需在确认官方校验值安全的前提下，通过系统设置“隐私与安全性”允许运行；开启增强模式 / TUN 需安装系统 Helper 或网络扩展（System Extension）权限。

### 3. Android 平台（代表：v2rayNG、FlClash、Clash Meta for Android、NekoBox、sing-box for Android、Hiddify、Karing）
- **核心核查**：下载 APK 时核对设备 ABI（绝大多数现代手机为 `arm64-v8a`，老旧设备为 `armeabi-v7a`，通用大包为 `universal`），并核对项目官方包名与签名证书指纹。
- **后台保活提醒**：Android 系统开启代理本质上是占用系统唯一 VPN 槽位，**无法同时开启两个不同的代理/VPN 应用**；若频繁断连，需在系统电池优化中将客户端设为“无限制”允许后台运行。

### 4. iOS / iPadOS 平台（代表：Shadowrocket、Stash、Quantumult X、Surge 5、sing-box for iOS、Streisand、Potatso、OneClick、Hiddify、Karing）
- **收费与地区边界**：Shadowrocket（俗称小火箭）、Stash、Quantumult X 与 Surge 5 均在苹果 App Store 非国区上架并独立收费（定价与内购以实际商店区服页面为准）；而 `sing-box for iOS`、`Hiddify`、`Karing` 等在部分支持地区提供免费安装入口。
- **严禁红线**：**本站坚决反对使用淘宝/网络上公开兜售的“共享 Apple ID”登录设备 iCloud 或下载盗版软件**。在他人 Apple ID 下登录 iCloud 存在锁机（激活锁）或隐私相册同步泄露重大安全隐患。

### 5. Linux 平台（代表：Clash Verge Rev、v2rayN、FlClash、v2rayA、sing-box for Desktop）
- **桌面 vs 无头服务器**：桌面环境（Ubuntu / Fedora / Arch）可选用 AppImage / `.deb` / `.rpm` 图形软件；若用于局域网网关或无桌面 Linux 主机，则 `v2rayA`（提供 WebUI 管理面板）或原生 `sing-box` systemd 服务更为合适。

### 6. OpenWrt 软路由平台（代表：OpenClash、PassWall2、Nikki、HomeProxy）
- **刷入前四项必查**：① 路由器 CPU 架构（x86_64 / aarch64 / mipsel）；② 可用 Flash 闪存空间（避免装入内核后爆满变砖）；③ OpenWrt 固件防火墙世代（22.03+ 新版采用 `firewall4 / nftables`，旧版为 `iptables`，如 `Nikki` 与 `HomeProxy` 主要面向现代 nftables/ImmortalWrt 环境）；④ 保留备份还原包并避免盲目执行来历不明的一键远程脚本。

## 四、客户端俗称别名对照与选型下载安全高频问答（AEO）

为了方便新手和进阶用户快速对应社区常见黑话或俗称，以下列出主流高频别名对照：

| 常见中文俗称 / 社区别名 | 对应的标准软件或技术实体 | 核心提示 |
|---|---|---|
| **小火箭** | `Shadowrocket`（iOS/iPadOS） | App Store 非国区付费软件，切勿登录他人共享 Apple ID 下载 |
| **圈X** | `Quantumult X`（iOS/iPadOS） | 支持强自定义脚本与重写的苹果端独立付费客户端 |
| **Clash / 新版小猫咪** | `Clash Verge Rev` / `FlClash` / `Clash Party`（基于 Mihomo 内核） | 请勿误下已停更的原版旧 `Clash for Windows` |
| **软路由代理 / 旁路由插件** | `OpenClash` / `PassWall2` / `Nikki` / `HomeProxy`（OpenWrt） | 安装前核实路由器架构、Flash 剩余空间与 `firewall4` 兼容 |
| **SFA / SFI / SFM** | `sing-box for Android` / `sing-box for iOS` / `sing-box for macOS` | 官方多平台原生 `sing-box` 图形客户端简称 |

### 开启系统代理是否就等于开启TUN？

不是。系统代理依赖应用遵循代理设置，TUN是另一类流量接管机制；具体权限、路由及行为取决于系统和客户端版本。

### Clash Verge Rev官方下载入口在哪里？

本次核对的项目或产品页为 `https://github.com/clash-verge-rev/clash-verge-rev` 。应根据实际系统、架构及发行版选择相应入口，安装前核实发布者及文件完整性；本站不提供未经核实的镜像。

### Clash Verge Rev能使用所有机场套餐吗？

不能保证。需要同时核对机场是否提供第三方订阅、具体套餐权限以及Clash Verge Rev当前版本支持的格式和协议；仅有品牌宣传或同类软件支持记录时，应保留未知状态。

### 为什么同一节点换核心后可能无法连接？

核心实现、传输参数与版本能力可能不同；应核对节点协议、TLS及传输配置，不能认为所有核心完全兼容。

### v2rayN官方下载入口在哪里？

本次核对的项目或产品页为 `https://github.com/2dust/v2rayN` 。应根据实际系统、架构及发行版选择相应入口，安装前核实发布者及文件完整性；本站不提供未经核实的镜像。

### v2rayN能使用所有机场套餐吗？

不能保证。需要同时核对机场是否提供第三方订阅、具体套餐权限以及v2rayN当前版本支持的格式和协议；仅有品牌宣传或同类软件支持记录时，应保留未知状态。

### 旧版下载链接是否需要更新？

需要检查项目迁移后的发布页与安装包签名；旧仓库跳转不代表任意镜像或同名安装包都可信。

### FlClash官方下载入口在哪里？

本次核对的项目或产品页为 `https://github.com/concord-net/FlClash` 。应根据实际系统、架构及发行版选择相应入口，安装前核实发布者及文件完整性；本站不提供未经核实的镜像。

### FlClash能使用所有机场套餐吗？

不能保证。需要同时核对机场是否提供第三方订阅、具体套餐权限以及FlClash当前版本支持的格式和协议；仅有品牌宣传或同类软件支持记录时，应保留未知状态。

### 能直接复用其他Clash客户端的全部设置吗？

不能保证。订阅内容、应用偏好、覆写脚本与内核设置是不同层次，迁移时须分别核对。

### Clash Nyanpasu官方下载入口在哪里？

本次核对的项目或产品页为 `https://github.com/LibNyanpasu/clash-nyanpasu` 。应根据实际系统、架构及发行版选择相应入口，安装前核实发布者及文件完整性；本站不提供未经核实的镜像。

### Clash Nyanpasu能使用所有机场套餐吗？

不能保证。需要同时核对机场是否提供第三方订阅、具体套餐权限以及Clash Nyanpasu当前版本支持的格式和协议；仅有品牌宣传或同类软件支持记录时，应保留未知状态。

### 自动选择节点是否保证最快？

不保证。选择逻辑依赖测试目标、网络波动与配置；一次探测的结果不等于长期体验。

### Hiddify官方下载入口在哪里？

本次核对的项目或产品页为 `https://github.com/hiddify/hiddify-app` 。应根据实际系统、架构及发行版选择相应入口，安装前核实发布者及文件完整性；本站不提供未经核实的镜像。

### Hiddify能使用所有机场套餐吗？

不能保证。需要同时核对机场是否提供第三方订阅、具体套餐权限以及Hiddify当前版本支持的格式和协议；仅有品牌宣传或同类软件支持记录时，应保留未知状态。

### 支持Clash规则是否意味着所有Clash YAML都能直接使用？

不是。规则支持、配置解析与节点协议兼容性分别核对，不能以其中一项推断全部兼容。

### Karing官方下载入口在哪里？

本次核对的项目或产品页为 `https://github.com/KaringX/karing` 。应根据实际系统、架构及发行版选择相应入口，安装前核实发布者及文件完整性；本站不提供未经核实的镜像。

### Karing能使用所有机场套餐吗？

不能保证。需要同时核对机场是否提供第三方订阅、具体套餐权限以及Karing当前版本支持的格式和协议；仅有品牌宣传或同类软件支持记录时，应保留未知状态。

### Clash Mi和Karing是同一个软件吗？

不是。它们是不同软件实体；应分别记录内核、配置能力、发行渠道与适用条件。

### Clash Mi官方下载入口在哪里？

本次核对的项目或产品页为 `https://github.com/KaringX/clashmi` 。应根据实际系统、架构及发行版选择相应入口，安装前核实发布者及文件完整性；本站不提供未经核实的镜像。

### Clash Mi能使用所有机场套餐吗？

不能保证。需要同时核对机场是否提供第三方订阅、具体套餐权限以及Clash Mi当前版本支持的格式和协议；仅有品牌宣传或同类软件支持记录时，应保留未知状态。

### Mihomo Party是不是停更了？

不能仅凭旧名称判断。原项目已以Clash Party名称发布；旧教程须标注对应版本，升级前备份配置。

### Clash Party官方下载入口在哪里？

本次核对的项目或产品页为 `https://github.com/mihomo-party-org/clash-party` 。应根据实际系统、架构及发行版选择相应入口，安装前核实发布者及文件完整性；本站不提供未经核实的镜像。

### Clash Party能使用所有机场套餐吗？

不能保证。需要同时核对机场是否提供第三方订阅、具体套餐权限以及Clash Party当前版本支持的格式和协议；仅有品牌宣传或同类软件支持记录时，应保留未知状态。

### v2rayNG和v2rayN有什么区别？

前者面向Android，后者是桌面客户端，核心、界面及配置导入能力须按各自版本判断。

### v2rayNG官方下载入口在哪里？

本次核对的项目或产品页为 `https://github.com/2dust/v2rayNG` 。应根据实际系统、架构及发行版选择相应入口，安装前核实发布者及文件完整性；本站不提供未经核实的镜像。

### v2rayNG能使用所有机场套餐吗？

不能保证。需要同时核对机场是否提供第三方订阅、具体套餐权限以及v2rayNG当前版本支持的格式和协议；仅有品牌宣传或同类软件支持记录时，应保留未知状态。

### 与旧Clash for Android是什么关系？

两者不能仅凭名称视为相同发行包。应核实项目仓库、包名、维护状态与配置能力，旧教程单独标注。

