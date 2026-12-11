<div align="center">
  <img src="docs/public/images/logo-horizontal.svg" alt="找机场 ZhaoJichang" width="280" />
  <h1>找机场 ZhaoJichang（<code>jichangz.homes</code>）</h1>
  <p><strong>找机场，不靠猜 · Zero Guesswork Editorial</strong><br />中文机场发现、套餐结构核查、真实性能证据与 AI 创作资源消费决策门户</p>

  <p>
    <img src="https://img.shields.io/badge/VitePress-1.6.4-343B72?style=flat-square" alt="VitePress" />
    <img src="https://img.shields.io/badge/Vue-3.5-42b883?style=flat-square" alt="Vue 3" />
    <img src="https://img.shields.io/badge/TypeScript-5.7-3178C6?style=flat-square" alt="TypeScript" />
    <img src="https://img.shields.io/badge/Search-Pagefind_1.6-EBCB61?style=flat-square&labelColor=22263D" alt="Pagefind" />
    <img src="https://img.shields.io/badge/Indexable-true-16A34A?style=flat-square" alt="Indexable True" />
    <img src="https://img.shields.io/badge/Cloudflare_Pages-Ready-F38020?style=flat-square" alt="Cloudflare Pages" />
    <img src="https://img.shields.io/badge/Apache-Ready-D22128?style=flat-square" alt="Apache" />
    <img src="https://img.shields.io/badge/Node-%3E%3D20_(v22)-22263D?style=flat-square" alt="Node" />
  </p>
</div>

---

## 核心定位与设计哲学

**找机场（ZhaoJichang）** 采用 **Z-Finder · 极简决策编辑风**（`#FAFAF8` 暖瓷白背景、`#343B72` 墨靛蓝主色、`#EBCB61` 麦穗金重点、`#101827` Dark Network Observatory 观测面板），致力于将网络订阅服务决策流程标准化为：

> **明确需求 → 查找资料 → 比较套餐 → 核对条件 → 查看证据 → 完成自主选择**

网站严格区分**商业推荐序列**与**客观数据比较**，绝不虚构综合评分、假测试数据、动态变价或自动化强推榜单。所有核心正文与数据表格均通过静态 HTML 输出，确保对搜索引擎爬虫与生成式问答引擎（GEO / AEO）直接可读。

---

## 八大独立核心工程

| 工程模块 | 规范路由 | 核心能力说明 |
|---|---|---|
| **Z-Finder 需求查找工作台** | `/find/` | 支持付款周期、首付预算、最低月度流量、一次性总流量、客户端与协议条件主动筛选；未知字段绝不视作满足条件 |
| **Z-Compare 横向比较** | `/compare/` | 支持 2–4 家品牌或套餐跨周期并列比对（实际首付、折合月价、名义每 GB、设备权益与已知局限） |
| **Z-Atlas 全品牌研究档案** | `/brands/` | 完整建档 34 家机场品牌，含第一主推**光速云旗舰万字深评**（固定 4 档首页展示 + 7 档详情全拆解） |
| **Z-Receipt 消费成本清单** | `/tools/cost/` | 计算首次实付现金流、折算月价、年支出、名义每 GB 成本、一次性流量预计月数及客户端独立采购费 |
| **Z-Evidence 事实证据中心** | `/evidence/` · `/lab/` | 归档 23 张原始测速与待核截图（原貌保留 `0B` / `Unknown` 字段）、374 条事实与 9 项已登记冲突 |
| **Z-Guide 网络与客户端百科** | `/clients/` · `/compatibility/` · `/network/` · `/diagnostics/` · `/intel/` | 28 款全平台客户端、34 品牌兼容性矩阵、15 项网络协议百科、规则式故障诊断工具与风险情报 |
| **Z-Creator AI 与短剧制作** | `/ai/` · `/ai/short-drama/` | 45 款通用 AI 工具 + 40 款 AI 短剧六类工序工具、九步制作全流程、成本预算器与版权授权检查 |
| **Z-Resources 免费资源中心** | `/resources/` | 48 份免费网络、SEO、建站、设计、办公、开源软件、学习及免费 AI 资源（明晰商用边界） |

---

## 核实规模与内容资产统计

| 数据集 / 指标 | 已核验规模 | 说明与来源边界 |
|---|---|---|
| **机场品牌总库** | **34 家** | 15 家指定商业推荐（#01 光速云领衔）+ 19 家其他收录（含 4 家隔离历史档案） |
| **套餐价格记录** | **231 条** | 保留实际付款、折合月价、流量重置口径与原始档案行号；外部在售状态保持诚实待核标注 |
| **跨库工具与资源** | **195 份原档 → 173 项去重实体** | 28 款代理客户端 · 45 款通用 AI 工具 · 48 份免费资源 · 40 款 AI 短剧工具 |
| **SEO / GEO / AEO 数据** | **2,748 组候选词 · 707 条问答 · 374 条事实** | 静态输出 86 个 HTML 页面（84 条带真实 `lastmod` 的规范 `sitemap.xml` URL） |
| **全站全文检索** | **Pagefind v1.6.0 (`zh-cn`)** | 已构建完整中文分词检索索引（84 页 / 28,190 词），支持名称/别名/问题即时搜索 |
| **测试截图与可视化** | **23 张截图 + Dark Network Observatory** | 完整区分历史文字记录、原始未压缩截图与理论原理示意 |

---

## 目录结构

```text
.
├── .node-version                 # 锁定 Node 22（适配 Cloudflare Pages 零配置构建）
├── package.json                  # scripts 与 engines (node >= 20)
├── data/                         # 统一结构化 JSON 底座（brands/plans/clients/ai/resources/short-drama/facts/conflicts）
├── docs/
│   ├── .vitepress/
│   │   ├── config.ts             # 主配置、Canonical、FAQPage/BreadcrumbList JSON-LD、Sitemap lastmod、环境变量验证钩子
│   │   └── theme/                # Z-Finder 原创布局、Vue 3 交互组件与 calculators.ts 纯函数
│   ├── brands/                   # 光速云旗舰万字深评及全 34 家独立品牌专题
│   ├── recommend/ · pricing/     # 推荐榜单口径、年付/一次性专题与需求查找
│   ├── clients/ · network/       # 28 客户端大全、Clash Verge Rev 专题、兼容性与网络技术百科
│   ├── ai/ · resources/          # 通用 AI 工具库、AI 短剧六类十页专题及免费资源中心
│   └── public/                   # robots.txt、_headers、_redirects、原创 SVG/PNG 封面与证据图像
├── deployment/
│   ├── apache/                   # 首选 Apache .htaccess、vhost.conf 与运维手册
│   └── cloudflare-pages/         # 备用 Cloudflare Pages _headers、_redirects、robots.production.txt 与指南
├── reports/                      # V2.0 SEO/GEO/AEO 审计报告与 V6.0 上线前验收档案
└── scripts/                      # 数据构建、页面生成、postbuild、SEO/Prelaunch 审计、IndexNow 与 Playwright QA
```

---

## 本地开发与全站验收命令

前置环境：`Node.js >= 20`（推荐 `v22`）、`npm`、`Python 3`。

```bash
# 1. 安装依赖
npm install

# 2. 启动本地热更新预览
npm run dev

# 3. 执行完整工程构建与本地 SEO/Pagefind 校验
# （包含 TypeScript 校验、7 项计算单测、VitePress 构建、postbuild、Pagefind 索引与 audit:seo）
npm run verify

# 4. 执行 V6.0 上线前全站 86 页四重自动验收
npm run audit:prelaunch

# 5. 检查全站内部链接与静态资源（Python）
python3 scripts/check_links.py

# 6. Chrome Headless 10 组视口（320px–1920px）与 7 项功能端到端验收
node scripts/playwright-qa.mjs

# 7. IndexNow 增量推送只读预览（绝不擅自发出外部 HTTP 请求）
npm run indexnow:dry
```

> 默认生产模式配置为 `process.env.INDEXABLE !== 'false'`；若需构建临时私密预览包，可显式传参 `INDEXABLE=false npm run build`。

---

## 部署配置与上线检查

### 1. Cloudflare Pages（零手动环境配置就绪）
- **构建命令**：`npm run build`
- **构建输出目录**：`docs/.vitepress/dist`
- **运行环境**：根目录 `.node-version`（`22`）及 `package.json` 已自动锁定 Node 22；`docs/public/` 已就绪生产级 `_headers`（全局安全响应头 + 静态资源缓存 + 仅 `/search/*` 与 `404.html` 携带 `X-Robots-Tag: noindex, nofollow`）、`_redirects`（`/reviews/` → `/brands/` `301`）及 `robots.txt`。
- **详细核验清单**：见 [deployment/cloudflare-pages/README-cloudflare.md](deployment/cloudflare-pages/README-cloudflare.md)。

### 2. Apache 静态托管（首选部署方案）
- 将静态构建产物 `docs/.vitepress/dist/` 部署至服务器 `DocumentRoot`，配套使用 [deployment/apache/.htaccess](deployment/apache/.htaccess) 与 `vhost.conf`（包含强制 HTTPS、`cleanUrls` 规则、`/reviews/` → `/brands/` `301`、真实 HTTP 404 以及局部 `/search/` `noindex` 保护）。
- **详细运维验证命令**：见 [deployment/apache/README-apache.md](deployment/apache/README-apache.md)。

### 3. 多搜索引擎站长验证（零占位符）
支持通过构建环境变量注入验证标签（未设置时不输出任何标签）：
`SITE_VERIFY_GOOGLE` / `GOOGLE_SITE_VERIFICATION` · `SITE_VERIFY_BING` / `BING_SITE_VERIFICATION` · `SITE_VERIFY_BAIDU` / `BAIDU_SITE_VERIFICATION` · `SITE_VERIFY_SHENMA` / `SHENMA_SITE_VERIFICATION`。具体接入与 IndexNow 推送步骤见 [reports/search-platform-setup.md](reports/search-platform-setup.md)。
