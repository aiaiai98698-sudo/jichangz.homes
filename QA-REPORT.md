# QA-REPORT.md｜真实浏览器（Chrome + Playwright）与功能验收报告

- **验证时间**：2026-12-11
- **浏览器环境**：Google Chrome headless via Playwright（10 组视口 × 7 个关键页面 = 70 次渲染检查）
- **10 组视口覆盖**：`320px, 375px, 390px, 430px, 768px, 820px, 1024px, 1280px, 1440px, 1920px`
- **横向溢出错误**：0 次
- **控制台错误**：0 条
- **页面脚本异常**：0 条
- **本地资源 4xx/5xx**：0 条

## 核心功能验收结果
- **PASS**｜HTTP 404 behavior：`status=404`
- **PASS**｜Z-Finder filter + empty state + reset：`matchedLight=true, emptyTriggered=true`
- **PASS**｜Z-Compare multi-brand comparison：`Default 4-brand comparison rendered`
- **PASS**｜Z-Receipt calculator：`Default 99元/年 calculates ¥8.25/月`
- **PASS**｜AI Short Drama budget calculator：`Default 60s * 3x + extras = ¥165`
- **PASS**｜Pagefind Chinese & alias search：`13/13 test queries returned hits`
- **PASS**｜Homepage fixed 4 plans & affiliate rel：`{"fixed4Ok":true,"affCount":16,"gsyHref":"https://sahude.gsyvipaff.com/#/?code=keqgvT5Y"}`

## 响应式视口检查汇总
PASS：全部 70 次跨视口检查均无横向滚动溢出（`scrollWidth <= innerWidth`）。
