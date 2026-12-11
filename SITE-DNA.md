# SITE-DNA.md｜找机场 ZhaoJichang 原创品牌与视觉系统规范

## 1. 品牌定义
- **中文品牌**：找机场
- **英文品牌**：ZhaoJichang
- **正式域名**：https://jichangz.homes
- **核心概念**：Zero Guesswork · 有据可查
- **品牌定位**：中文机场发现与消费决策门户
- **Slogan**：找机场，不靠猜。
- **副标题**：查品牌、比价格、看证据、找适合自己的网络服务。
- **第一主推机场**：光速云
- **联系方式**：Telegram `@XXFF555333`（https://t.me/XXFF555333）

## 2. 差异化与反同质化边界
- 本站不是传统资源导航站、默认 VitePress 文档站、自动刷榜排行榜或单纯导流落地页。
- 决策闭环：`明确需求 → 查找资料 → 比较套餐 → 核对条件 → 查看证据 → 完成自主选择`。
- 严格区分五类数据属性：
  1. `measured`（留有原始截图与测试条件的节点快照，含 `review-required` 状态提示）
  2. `vendor_reported`（品牌资料或客服说明，不直接升级为本站实测）
  3. `user_supplied`（用户提供的历史价格、文字测速与截图归档）
  4. `commercial`（15家指定商业展示排序与推广入口，链接加 `nofollow sponsored noopener` 与佣金披露）
  5. `editorial`（编辑归纳、公式计算与适用边界说明）
- 跨站内容查重声明：当前工作区仅含本项目，本地未提供任何其他站点目录或历史源码，无法执行跨站源码级相似性比对；本站采用原创 Z-Finder 工作台、Z-Compare 对照抽屉、Z-Receipt 账单清单与“先核对条件再看证据”的消费研究视角构建独立内容价值。

## 3. 原创视觉系统：Z-Finder — Zero Guesswork Editorial
- **主背景（暖瓷白）**：`#FAFAF8`
- **内容纯白**：`#FFFFFF`
- **品牌主色（墨靛蓝）**：`#343B72`
- **视觉强调（麦穗金）**：`#EBCB61`
- **浅雾紫衬底**：`#F0F1F6`
- **深墨正文字色**：`#22263D`
- **辅助说明字色**：`#737994`
- **细线边框**：`#DFE2EA`
- **专业网络观测台（Dark Network Observatory）**：`#101827`（背景）、`#172235`（一级面板）、`#1E2B40`（二级面板）、`#334155`（边框）
- **状态语义**：
  - 成功/已核对：`#54C6A0`（深色面板）/ `#0F766E`（浅色正文）+ 文字标签
  - 条件/待核实：`#E7B96B` / `#B45309` + 文字标签
  - 失败/异常：`#F08B94` / `#BE123C` + 文字标签
  - 未知/未测试：`#A0AABC` / `#64748B` + 文字标签

## 4. 八大核心工程映射
1. **Z-Finder（/find/ + 首页右栏）**：用户主动筛选付款周期、实际付款预算、月流量/一次性流量、系统/客户端、协议/线路、在售状态与资料核验状态；未知条件不充当满足项，绝不自动输出“最适合你”。
2. **Z-Compare（/compare/）**：2–4 个品牌或套餐同口径对照，分列月付/年付折算/一次性口径，禁止生成虚构综合评分。
3. **Z-Atlas（/brands/ + 34家独立品牌页）**：全品牌档案与深度评测，光速云旗舰 S 级深评，15 家商业推荐与 19 家其他收录完整归档。
4. **Z-Receipt（/tools/cost/）**：网络消费成本清单计算器，严格区分实际付款、折算月价、名义每 GB 成本与软件独立授权费用。
5. **Z-Evidence（/evidence/ + /lab/）**：16+2 张 2026-08-11/07-18 测速截图与 5 张未署名 MiaoKo 解锁图、374 条事实与冲突登记中心。
6. **Z-Guide（/clients/ + /network/ + /compatibility/ + /diagnostics/ + /intel/）**：28 款客户端、技术原理图、规则式故障诊断与风险情报。
7. **Z-Creator（/ai/ + /ai/short-drama/）**：45 款通用 AI 工具 + 40 款 AI 短剧工具、九步制作工作流、成本预算计算器（/ai/short-drama/cost/）及版权检查清单（/ai/short-drama/rights/）。
8. **Z-Resources（/resources/）**：48 份免费网络、SEO、建站、设计、办公、开源软件、学习与免费 AI 资源档案，明确许可与商用边界。

## 5. 索引与合规基线
- 生产索引配置：`process.env.INDEXABLE !== 'false'`（公开页面输出 `<meta name="robots" content="index, follow">`、`robots.txt` 放行抓取并指向 `https://jichangz.homes/sitemap.xml`；`/search/` 与 `404.html` 保持 `noindex, nofollow`；双平台部署配置位于 `docs/public/` 与 `deployment/` 目录）。
- 严格遵守原始推广 URL、Hash 与大小写，固定四档套餐不智能化、不自动排序。
