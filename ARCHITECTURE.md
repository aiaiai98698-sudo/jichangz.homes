# ARCHITECTURE.md｜找机场 ZhaoJichang 系统架构与路由规划

## 1. 技术栈与目录结构
- **框架**：VitePress 1.6 + Vue 3.5 + TypeScript 5.7
- **搜索**：Pagefind（静态构建后生成中文分词索引 `docs/.vitepress/dist/pagefind/`）
- **数据层 (`data/`)**：由 `scripts/build_database.py` 从原始 9 份 TXT 与测速资料包解析生成，全站 Vue 组件与 Markdown 页面统一读取。
- **核心目录**：
  - `docs/.vitepress/config.ts`：站点路由、七大一级导航、开发期 `noindex` 控制、Sitemap 过滤与 JSON-LD 注入。
  - `docs/.vitepress/theme/`：Z-Finder 原创主题（CSS Variables、自定义 Layout、三栏 Footer、全局搜索弹窗、品牌/价格/图表/计算器/证据组件）。
  - `docs/public/images/`：原创品牌 Logo、Mark、Favicon、OG 封面 SVG。
  - `docs/public/evidence/`：只读归档的 23 张原始实测/待核归属截图。
  - `deployment/apache/` 与 `deployment/cloudflare-pages/`：双套静态部署配置与候选 `robots.txt` / `_headers` / `.htaccess`。

## 2. 一级导航与核心路由规划
1. **机场推荐 `/recommend/`**：综合推荐、`/recommend/ranking/` 客观口径说明、`/recommend/selection-guide/` 新手与场景选购指南。
2. **找套餐 `/pricing/`**：套餐价格总览、`/pricing/yearly/` 年付机场研究、`/pricing/one-time/` 不限时套餐研究、`/pricing/ranking/` 价格比较口径、`/find/` Z-Finder 需求查找工作台。
3. **品牌研究 `/brands/`**：34 家品牌总览（`Z-Atlas`）与 34 个规范品牌详情页 `/brands/{slug}/`（光速云 `/brands/guangsuyun/` 旗舰深评）。
4. **使用指南 `/guides/`**：使用教程总览、`/clients/` 全平台客户端百科（含 `/clients/clash-verge-rev/`）、`/compatibility/` 兼容查询、`/network/` 网络技术百科（含 `/network/iepl-iplc/`）、`/diagnostics/` 故障诊断、`/intel/` 风险情报。
5. **AI与创作 `/ai/`**：45 款通用 AI 工具目录、`/ai/short-drama/` AI 短剧与 AI 漫剧专题（含 `/script/`、`/image/`、`/video/`、`/studio/`、`/audio/`、`/editing/`、`/workflow/`、`/cost/`、`/rights/`、`/troubleshooting/`）。
6. **免费资源 `/resources/`**：48 份免费资源目录与八大分类许可研究。
7. **数据与工具 `/research/`**：研究枢纽、`/compare/` Z-Compare、`/tools/cost/` Z-Receipt 成本清单、`/tools/` 工具合集、`/evidence/` Z-Evidence、`/lab/` Dark Network Observatory 实验室聚合。

## 3. 可信度与法律信息页面
- `/about/` · `/methodology/` · `/editorial-policy/` · `/disclosure/` · `/privacy/` · `/terms/` · `/disclaimer/` · `/contact/` · `/corrections/` · `/changelog/` · `/sitemap/` · `/search/` · `/offers/` · `/scenarios/` · `/reviews/`
