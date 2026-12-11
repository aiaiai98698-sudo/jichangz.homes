# 找机场 ZhaoJichang V6.0 升级前基线与增量改造记录（`prelaunch-seo-audit.md`）

- **正式域名**：`https://jichangz.homes`（已锁定唯一主域名，严禁混用 `jichangz.blog` / `jichangs.homes` / `jichangl.homes`）
- **继承前序**：完整继承 V29.0 建站产出及《高级预防性 SEO / GEO / AEO 全站审计 V2.0》的初审 + 复测档案（未重生成任何万字正文，仅实施基础设施补齐）

## 1. 升级前（V2.0 初审基线）与当前（V6.0 就绪）状态对照

| 审计维度 | 初审只读基线 | V6.0 初始化完成状态 | 证据路径 |
|---|---|---|---|
| **站点规模与 Sitemap** | 87 HTML / 85 Sitemap URL（无 `<lastmod>`，含孤岛页 `/reviews/`） | **86 HTML / 84 规范 Sitemap URL（84/84 真实 `<lastmod>`，`/reviews/` 301→`/brands/`）** | `.prod-candidate/sitemap.xml` |
| **孤岛页与内链** | 1 处孤岛（`/reviews/`，`0` 入站） | **`0` 孤岛页，`9,240` 内部链接/资源 `0` 坏链** | `reports/prelaunch-seo-validation.json` |
| **推广外链合规** | `77/78`（`brands/roxi/` 有 1 处缺失 `nofollow sponsored`） | **`77/77` 完整携带 `nofollow sponsored noopener noreferrer`** | `docs/.vitepress/config.ts` |
| **站长验证准备（§09）** | 仅代码注释未接入 Head 环境变量钩子 | **4 大平台（Google/Bing/百度/神马）环境变量零占位符注入机制已就绪** | `docs/.vitepress/config.ts` |
| **IndexNow 工具（§20）** | 仅支持 `--dry-run` 读取全量 | **新增 `--verify-key`、`--diff` URL 去重队列与严格 `--live` 阻断守卫** | `scripts/indexnow.mjs` |
| **四重自动化验收（§19）** | 仅正则级基础校验 | **新增 `scripts/audit-prelaunch-seo.mjs`：dev 与 prod-candidate 双环境 86/86 全 PASS** | `reports/prelaunch-seo-progress.json` |
| **多爬虫抓取一致（§08）** | 未分 UA 对照检验 | **Normal / Googlebot / bingbot / Baiduspider / yisouspider 返回逐字节一致 HTML** | Step 3 探针实测 |
