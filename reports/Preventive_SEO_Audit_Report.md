# 找机场 ZhaoJichang 高级预防性 SEO / GEO / AEO 全站审计与复测报告（V2.0）

- **审计对象**：找机场 ZhaoJichang（`https://jichangz.homes`）
- **第一主推**：光速云（`https://sahude.gsyvipaff.com/#/?code=keqgvT5Y`）
- **审计标准**：《高级预防性 SEO / GEO / AEO 全站审计 V2.0》
- **审计与复测日期**：2026-12-11
- **上线放行结论**：**本地开发与 SEO 技术闸门已就绪（P0 = 0 / P1 = 0 / FAIL = 0）——可纳入“发布前商业/人工核验放行队列”**；受公网未上线及授权边界约束，线上 HTTPS/DNS、站长平台（GSC/Bing）、真实 CrUX 与跨站查重（共 `13%` 权重）维持 `BLOCKED`，且 18+5 张截图人工复核与 231 条实时在售价格核验仍须在授权上线前完成人工确认。

---

## 1. 修复前后对比与执行摘要

| 指标 | 修复前（初审只读） | 修复后（独立复测） | 变化摘要 |
|---|---:|---:|---|
| 暂定已测健康分 | `72.99%` (`63.5 / 87`) | **`95.40%`** (`83.0 / 87`) | **+22.41 个百分点** |
| 可评估权重覆盖率 | `87.00%` (`87 / 100`) | `87.00%` (`87 / 100`) | 余 `13%` 为未上线/外部 `BLOCKED` |
| 检查项状态分布 | `PASS=14 / FAIL=2 / WARN=9 / BLOCKED=5` | **`PASS=23 / FAIL=0 / WARN=2 / BLOCKED=5`** | `FAIL` 与全部技术 `P1/P2` 清零 |
| 孤岛页数 | `1`（`/reviews/`，`0` 入站） | **`0`** | `/reviews/` 301 整合至 `/brands/` |
| 推广链接 `nofollow sponsored` | `77 / 78`（1 处缺失） | **`77 / 77` (`missing=0`)** | 含 `config.ts` 全局注册表兜底 |
| 高相似品牌页对（8-gram ≥ 0.45） | `18` 组（最高 `0.616`） | **`0` 组** | 去模板化 + 光速云实付差额解析 |
| 高相似专题/工具页对（8-gram ≥ 0.45） | `5` 组（最高 `0.759`） | **`0` 组** | 组件/附表去重，意图边界清晰 |
| `/scenarios/` 与短剧排查汉字深度 | `303` 与 `670` | **`2083`**（7 `h2`）与 **`2129`**（6 `h2`） | 内容扩写达深度标准 |
| 生产候选 Sitemap `lastmod` | `0 / 85` | **`84 / 84` (`100%`)** | 按真实 `updatedAt` 输出，排除 `/reviews/` |
| `og:image` 与 `FAQPage` JSON-LD | SVG / `0` 页 | **1200×630 PNG (`200`) / 68 页** | 抽样校验 `faqParityOk=true` |

---

## 2. 六大权重维度得分表（复测后暂定）

> 严格执行 V2.0 §12 计算口径：`可评估权重 = PASS + FAIL + WARN`；`覆盖率 = 可评估权重 / 适用总权重`；`已测得分 = (PASS权重 + 0.5 × WARN权重) / 可评估权重 × 100`。**本内部健康度得分为暂定，不代表 Google 或 Bing 官方评分。**

| 维度 | 总权重 | 适用 | 可评估 | 覆盖率 | 已测得分 | 剩余 `WARN` / `BLOCKED` 项 |
|---|---:|---:|---:|---:|---:|---|
| 1. 抓取、索引、规范化、Sitemap 与 Robots | 25 | 25 | 22 | 88.00% | **100.00%** (22.0/22) | `BLOCKED`: `CHK-LIVE-CRAWL` (3) |
| 2. 内容真实性、原创差异化与商业合规 | 20 | 20 | 16 | 80.00% | **100.00%** (16.0/16) | `BLOCKED`: `CHK-CROSS-SITE` (4) |
| 3. GEO / AEO 与内容完整性 | 20 | 20 | 17 | 85.00% | **100.00%** (17.0/17) | `BLOCKED`: `CHK-AI-SEARCH` (3) |
| 4. E-E-A-T、事实可验证性与证据追溯 | 15 | 15 | 15 | 100.00% | **73.33%** (11.0/15) | `WARN`: 截图人工复核 (4) + 在售/词量核验 (4) |
| 5. HTML Head、结构化数据与 SERP 呈现 | 10 | 10 | 8 | 80.00% | **100.00%** (8.0/8) | `BLOCKED`: `CHK-SERP-LIVE` (2) |
| 6. 移动端、性能、Pagefind 与部署准备 | 10 | 10 | 9 | 90.00% | **100.00%** (9.0/9) | `BLOCKED`: `CHK-CRUX-FIELD` (1) |
| **合计（复测后暂定）** | **100** | **100** | **87** | **87.00%** | **95.40%** (83.0/87) | **`BLOCKED = 13` 权重 ｜ `WARN = 8` 权重** |

---

## 3. 独立复测命令与客观实测证据

1. **`npm run verify`**：
   - `tsc --noEmit` 0 报错；
   - `node scripts/test-calculators.mjs` **7/7** 边界单测全部 PASS；
   - `vitepress build docs && node scripts/postbuild.mjs` 成功产出 **86 个 HTML**；
   - `Pagefind v1.6.0` 索引 **84 页 / 28,190 词**；
   - `node scripts/audit-seo.mjs` **86 pages, P0=0, P1=0, P2=0**。
2. **`npm run audit:prod-candidate`**：
   - 隔离产物 `.prod-candidate/` 输出 `sitemapUrls=84`、`robots=Allow:/`、`home=index,follow`、`search=noindex`；`indexnow.mjs --dry-run`（未发送外部请求）输出 84 条。
3. **`python3 scripts/check_links.py`**：
   - 全站 **9,240** 条内部链接与资源校验，`broken=0`。
4. **`node scripts/playwright-qa.mjs`**：
   - Chrome Headless 覆盖 `320px–1920px` **10 组视口 × 7 页 = 70 次渲染检查**，横向溢出 `0`、控制台/脚本异常 `0`、资源 `4xx/5xx = 0`；7 项核心功能（HTTP 404、Z-Finder 筛选与空态、Z-Compare 对比、Z-Receipt 计算、AI 短剧预算、13/13 Pagefind 查询、首页固定 4 档与推广链接 `rel`）全部 **PASS**。
5. **E3 复测探针（针对更新后 `http://localhost:4173`）**：
   - `/images/og-cover.png` 返回 `HTTP 200 image/png`、`/robots.txt` `200`、`/rss.xml` `200`、`/pagefind/pagefind.js` `200`、`/non-existent-check-404/` 返回真实 `404`。
   - 对 `/brands/guangsuyun/` 与 `/evidence/` 执行整页滚动后校验所有懒加载截图，`brokenImgs = []`（0 破图）；`FAQPage` JSON-LD 与可见 DOM `<h3>` 标题一致性校验 `faqParityOk = true`。

---

## 4. 全部 30 项检查状态表

- **状态总计**：`PASS = 23` ｜ `WARN = 2` ｜ `BLOCKED = 5` ｜ `FAIL = 0` ｜ `NOT_RUN = 0` ｜ `N/A = 0`
- 详单见机器可读文件：[preventive-seo-progress.json](./preventive-seo-progress.json) 与 [preventive-seo-findings.json](./preventive-seo-findings.json)。

---

## 5. 仍开放项与上线前待人工/外部确认清单

1. **P2（人工/商业核验，非代码错误）—— `SEO-P2-EVIDENCE-AND-PLANS-VERIFICATION`**：
   - `data/audit-summary.json` 中 18 张测速截图待人工签字复核（`review-required`）、5 张无署名光速云 MiaoKo 截图待确认归属（`attribution-pending`）；
   - 231 条原始套餐记录在售状态与 15 家商业推荐最新实付/优惠码 `AMM` 须在发布前进行人工实时复核。
2. **P3（低优先级细节优化）—— `SEO-P3-LEGAL-H2-POLISH`**：
   - 短篇法务声明页（`/contact/`、`/disclaimer/`、`/editorial-policy/`、`/privacy/`、`/terms/`）当前无 `<h2>` 结构；`/network/iepl-iplc/` 共有 5 条站内入站链接，可按需补充专题内链。
3. **BLOCKED（需上线授权或跨站权限）—— `SEO-BLK-EXTERNAL-PROD-AND-WEBMASTER`**：
   - 公网域名 HTTPS/301 跳转实测、Apache 上线摘除 `.htaccess` 全局 `X-Robots-Tag` 后的线上验证；
   - Google Search Console、Bing Webmaster Tools、真实用户现场 CrUX（LCP/INP/CLS）、外部 AI 搜索引用实测；
   - 与历史项目（`jichangz.blog`、`jichangs.homes`、`jichangl.homes`）的跨站源码级查重。
