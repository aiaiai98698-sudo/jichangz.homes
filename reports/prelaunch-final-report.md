# 找机场 ZhaoJichang 上线前 SEO/GEO/AEO 基础设施初始化 V6.0 最终交付报告

- **报告路径**：`reports/prelaunch-final-report.md`
- **交付日期**：2026-12-11
- **发布门槛结论**：**本地开发验证 PASS + 隔离生产候选验证 PASS —— 进入 `awaiting-deployment / awaiting-approval`（严格按要求未执行公网部署、Git 提交/推送或外部提交）**。

---

## 【网站】基本工程与授权边界
- **正式主域**：`https://jichangz.homes`（第一主推：**光速云**；联系：`@XXFF555333`）
- **技术栈与构建**：`VitePress v1.6.4` + `Vue 3.5` + `TypeScript 5.7` + `Pagefind v1.6.0 Extended (zh-cn)`｜包管理器：`npm`（Node 22 `.node-version` + `"engines": {"node": ">=20"}`）
- **构建命令**：默认开发构建 `npm run build`（`indexable: false`）｜生产候选验证 `npm run audit:prod-candidate`｜Prelaunch 校验 `npm run audit:prelaunch`
- **输出目录**：`docs/.vitepress/dist/`（开发态）与 `.prod-candidate/`（`INDEXABLE=true` 隔离验证目录，未托管未发布）
- **部署平台准备**：首选 **Apache**（`deployment/apache/.htaccess`、`vhost.conf`、`README-apache.md`）｜备用 **Cloudflare Pages**（`deployment/cloudflare-pages/_headers`、`_redirects`、`robots.production.txt`、`README-cloudflare.md`）

## 【URL】规范化、尾斜杠与重定向
- **规范策略**：`cleanUrls: true` + 目录型规范路径 `https://jichangz.homes/.../`；`86` 个构建 HTML 页面（85 路由 + `404.html`）100% 输出唯一自引用 Canonical，零旧域名（`jichangz.blog` / `jichangs.homes` / `jichangl.homes`）及零本机绝对路径泄漏。
- **孤岛收口 301**：已移除原孤岛重复页面 `/reviews/`，并在 Apache `.htaccess`（`RewriteRule ^reviews/?$ /brands/ [R=301,L]`）与 CF Pages `_redirects`（`/reviews /brands/ 301`）双向配置 301 跳转至 `/brands/`。
- **404 保护**：未知路径（`/non-existent-v6-check/`）在本地 Preview 与隔离 `.prod-candidate` HTTP 服务下均返回真实 `HTTP 404`（不回退首页 `200`）。

## 【SEO Head】Metadata 与 Schema 结构化数据
- **Head 一致性**：`86/86` 构建页面均含唯一 `<title>`、`og:url`、`<link rel="canonical">`、`lang="zh-CN"`；非 404/搜索页面均含唯一 `<h1>` 与 `meta description`（零重复）。
- **OG 与社交封面**：全站 `og:image` 与 `twitter:image` 指向 `https://jichangz.homes/images/og-cover.png`（`1200×630`，实测 `HTTP 200 image/png`，`67,867` bytes）。
- **Schema JSON-LD**：全站输出合法 JSON-LD（`BreadcrumbList`、`Article`/`TechArticle`、`CollectionPage`、`WebApplication`、`HowTo`、`Dataset`、`Organization`/`WebSite`、`SearchResultsPage`），其中 **68 页** 同步输出与可见 DOM `<h3>` 一致的 `FAQPage`（Playwright E3 校验 `faqParityOk=true`），零虚假评分或评论。
- **站长验证钩子**：`docs/.vitepress/config.ts` 通过 `GOOGLE_SITE_VERIFICATION` / `BING_SITE_VERIFICATION` / `BAIDU_SITE_VERIFICATION` / `SHENMA_SITE_VERIFICATION` 按需注入，未设环境变量时 HTML 零占位符。

## 【Sitemap】XML Sitemap、HTML 网站地图与 RSS
- **生产候选 XML Sitemap（`.prod-candidate/sitemap.xml`）**：严格包含 **84 个规范可索引 URL**，`84/84` 均具备基于 frontmatter `updatedAt` 的真实 `<lastmod>`，已自动排除 `/search/`、`404.html` 及已合并的 `/reviews/`；实测 `Content-Type: application/xml`（`8,937` bytes）。
- **开发环境**：`docs/.vitepress/dist/` 因 `indexable: false` 不生成公开 `sitemap.xml`（`/sitemap.xml` 返回 `404`）。
- **HTML 地图与 RSS**：`/sitemap/` 提供全站分栏可读链接目录；`/rss.xml` 返回 `HTTP 200 text/xml`（`4,022` bytes）。

## 【Robots/抓取】分环境规则与多引擎爬虫实测
- **开发态**：`/robots.txt` 返回 `200 text/plain`（`User-agent: * / Disallow: /`），所有 86 个 HTML 输出 `<meta name="robots" content="noindex, nofollow">`。
- **生产候选**：`robots.txt` 输出 `User-agent: * / Allow: /` 与 `Sitemap: https://jichangz.homes/sitemap.xml`；84 页输出 `index, follow`，`/search/` 与 `404.html` 保持 `noindex, nofollow`（`_headers` 同步输出局域 `X-Robots-Tag: noindex, nofollow`）。
- **多爬虫 UA 同等响应实测**：对 `.prod-candidate` 启本地 HTTP 服务，分别以 `Normal`、`Googlebot`、`bingbot`、`Baiduspider`、`YisouSpider` 请求 `/`、`/brands/guangsuyun/`、`/ai/short-drama/`，返回**逐字节完全一致**的 `HTTP 200 HTML`（`54,618` / `58,674` / `85,239` bytes），无差异化返回或错误拦截。

## 【内容】分级正文保护、数据底座与机械重复治理
- **原始档案保护**：完整保留 8 份知识母档案，导入 34 品牌（15 商业推荐+19 其他，含 4 历史隔离）、231 原始价格行、28 客户端、45 AI 工具、48 免费资源、40 短剧工具（195→173 去重实体）、374 事实、707 问答。
- **静态 HTML 可提取性与去重**：禁用 JS（E3 `javaScriptEnabled: false`）与静态 `<main>` 审计确认全站 `<ClientOnly>=0`；34 家品牌页及专题/工具页两两 8-gram Jaccard ≥ `0.45` 对数均已压降至 **`0` 组**；`/scenarios/`（`2083` 汉字）与 `/ai/short-drama/troubleshooting/`（`2129` 汉字）均扩写通过。
- **待人工商业与证据复核（未修改未伪造）**：`data/audit-summary.json` 中 18 张测速截图待人工复核（`review-required`）、5 张无署名光速云 MiaoKo 截图归属待核（`attribution-pending`），以及 231 条套餐实时在售状态（当前 `0` 外部实时验证），已统一记录在 `reports/content-repair-queue.json`。

## 【内链】全站链接图谱与商业外链合规
- **全站链接**：`python3 scripts/check_links.py` 校验 `9,240` 条内部链接与资源，**`broken = 0`**；全站非 404/非搜索/非首页页面 `orphanPages = []`。
- **商业合规**：光速云保持第一推荐及首页固定 4 档（无智能化排序），全站 `77/77` 条推广外链均携带 `rel="nofollow sponsored noopener noreferrer"` 与佣金披露（`missing_rel = 0`）。

## 【构建】命令、校验结果与产物清单
- `npm run verify`（`tsc --noEmit`、`test:calc` 7/7、VitePress build 86 HTML、Pagefind v1.6.0 `84` 页 / `28,190` 词、`audit:seo` P0=0/P1=0/P2=0）—— **exit 0 (PASS)**
- `npm run audit:prod-candidate`（`sitemapUrls=84`, `lastmods=84`, `robots=Allow:/`, `home=index,follow`, `search=noindex`, `IndexNow --dry-run` 84 URL）—— **exit 0 (PASS)**
- `npm run audit:prelaunch`（86/86 HTML 与 `.prod-candidate` 四重自动验收：`PASS=86, FAIL=0, S_blockers=0`）—— **exit 0 (PASS)**
- `node scripts/playwright-qa.mjs`（10 组视口 × 7 页 = 70 次渲染无溢出，7 项交互功能全部 PASS）—— **exit 0 (PASS)**
- `http://localhost:4173/` 本地预览服务持续运行中（`task-748`）。

## 【搜索平台】Google / Bing / 百度 / 神马接入现状
- **本地技术准备**：`PASS`（环境变量验证码注入、`sitemap.xml`、生产 `robots.txt`、`FAQPage` 等 JSON-LD、多爬虫 UA HTTP 200 验证、`scripts/indexnow.mjs --dry-run --verify-key --diff`）。
- **外部验证与收录**：**未执行（`awaiting-deployment / blocked`）**—— 尚无域名公网访问、DNS 权限与平台验证码/账号权限，不虚构任何收录或排名数据。具体操作见 `reports/search-platform-setup.md`。

## 【发布门槛】分层验收状态总结
- **开发本地预览（`docs/.vitepress/dist/`）**：**PASS**（严格 `noindex, nofollow` + `Disallow: /` + Pagefind 本地可用）。
- **隔离生产候选（`.prod-candidate/`）**：**PASS**（`84` URL 带真 `lastmod`、`/search/` 严格 `noindex`、`_headers` 与 `_redirects` 就绪）。
- **生产公网环境**：**AWAITING DEPLOYMENT / APPROVAL**（未经明确授权不得部署、推送或提交）。
- **搜索平台接入与现场指标**：**BLOCKED（待上线后执行）**（GSC / Bing / 百度 / 神马验证与 Submit、IndexNow `--live`、真实 CrUX 现场性能）。

## 【需要用户人工完成】上线清单
1. **核对证据与商业在售状态**（上线前）：人工审定 `data/audit-summary.json` 中 18 张 `review-required` 与 5 张 `attribution-pending` 图片，核实 15 家商业推荐品牌最新在售套餐金额与优惠码 `AMM`。
2. **确认并授权部署方式（Apache 或 Cloudflare Pages）**：
   - **若部署 Apache**：在正式域名与服务器确认后，移除 `deployment/apache/.htaccess` 第 42 行的全局 `Header always set X-Robots-Tag "noindex, nofollow"`（**保留紧随其后的 `<If>` 局部 `/search/` 与 `404.html` 规则**），执行 `INDEXABLE=true npm run build` 上传 `docs/.vitepress/dist/`。
   - **若部署 Cloudflare Pages**：绑定自定义域名 `jichangz.homes`、开启 `Full (strict)` SSL 与 Always Use HTTPS、配置 `www -> 裸域` 301 Redirect Rule、确认 WAF 未阻拦 Verified Bots，并设置构建命令 `INDEXABLE=true npm run build`。
3. **完成多平台站长验证与 Sitemap 提交（上线并 `curl -I` 验证线上 200 后）**：
   - 将 GSC / Bing / 百度 / 神马真实验证码注入构建环境变量重编（或采用 DNS TXT / 公开验证文件），再依次向 Google Search Console、Bing Webmaster Tools、百度搜索资源平台提交 `https://jichangz.homes/sitemap.xml`；
   - 按需生成并部署 `docs/public/<INDEXNOW_KEY>.txt` 后运行 IndexNow 推送变更 URL。
