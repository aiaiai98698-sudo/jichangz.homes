# HANDOFF.md｜找机场 ZhaoJichang 交付与后续授权清单

## 1. 当前本地预览与运行方式
- **开发预览**：在工作区根目录执行 `npm run dev` 或 `npm run preview`（默认加载 `docs/.vitepress/dist/` 静态产物）。
- **全量校验**：`npm run verify`（依次执行 TypeScript 类型检查、7 项计算器单元测试、VitePress 静态构建、postbuild 与 Pagefind 中文索引、87 页 SEO 只读审计）。
- **浏览器验收**：`node scripts/playwright-qa.mjs`（使用本地 Chrome headless 验证 10 组视口与全部交互工具）。

## 2. 索引发布与待核验说明
1. **正式公网索引配置（`indexable: true`）**：按正式上线授权，仓库已切换 `process.env.INDEXABLE !== 'false'`，默认 `npm run build` 即生成全量 `sitemap.xml`、生产 `robots.txt`、`Allow: /`、公开页面 `index, follow`（`/search/` 与 `404.html` 维持 `noindex, nofollow`）以及零全局 `noindex` 的 `_headers` / Apache `.htaccess`；如需锁定临时暂存环境可显式传入 `INDEXABLE=false`。
2. **线上验证与搜索引擎接入**：代码推送至 GitHub 并完成 Cloudflare Pages 或 Apache 托管部署后，可参考 `reports/search-platform-setup.md` 进行 Google Search Console / Bing Webmaster Tools / 百度站长认证与 `https://jichangz.homes/sitemap.xml` 提交。
3. **跨站内容查重**：本地工作区未提供其他站点源码目录，已按规范在 `data/data-conflicts.json` 与 `SITE-DNA.md` 如实记录限制，未虚构查重率。
4. **外部待核实事实清单**：
   - 全部 34 家品牌的实时在售状态、最新套餐定价、光速云 `AMM` 优惠码适用范围及当前有效退款政策。
   - 16 张 2026-08-11 截图与 2 张 2026-07-18 截图处于 `review-required`（其中 `可信云` 完整年月日由批次推断）。
   - `光速云测试图解锁图` 5 张 MiaoKo 截图图面未含品牌文字标识，当前标为“图面未含品牌标识/待核归属”。
   - 28 款客户端、45 款 AI 工具、48 份免费资源与 40 款 AI 短剧工具的最新商店售价/积分兑换率与实际成片生成测试。
