# 找机场 ZhaoJichang 多搜索引擎平台接入与 IndexNow 实操指南（V6.0）

- **正式站点**：`https://jichangz.homes`
- **XML Sitemap 正式入口**：`https://jichangz.homes/sitemap.xml`（当前隔离候选产出 `84` 条规范 URL，已排除 `/search/`、`404.html` 及已合并 `/reviews/`）
- **RSS 订阅源**：`https://jichangz.homes/rss.xml`
- **环境前置铁律**：本手册的所有外部提交步骤**必须仅在正式授权上线、DNS 切换完毕、且通过 `curl -I https://jichangz.homes/sitemap.xml` 返回 `200 application/xml` 后执行**。开发期（`indexable: false`）禁止提交任何搜索引擎。

---

## 一、四平台零占位符验证码接入方法（`docs/.vitepress/config.ts`）

本项目已在 `docs/.vitepress/config.ts` 内置环境变量读取逻辑（未设置环境变量时**绝对不会**向源码或 HTML 写入任何假验证码或占位符）。获取官方验证码后，在生产构建命令前注入对应环境变量即可：

```bash
GOOGLE_SITE_VERIFICATION="<真实Google验证码>" \
BING_SITE_VERIFICATION="<真实Bing_msvalidate.01>" \
BAIDU_SITE_VERIFICATION="<真实百度验证码>" \
SHENMA_SITE_VERIFICATION="<真实神马验证码>" \
INDEXABLE=true npm run build
```

> 若选择 DNS TXT 记录验证（如 Google Search Console 域名资源 `jichangz.homes`）或上传平台指定独立 HTML 验证文件至 `docs/public/`，则无需配置上述 Meta 环境变量。

---

## 二、各搜索平台人工接入与提交清单

| 搜索平台 | 真实接入入口 | 推荐验证方式 | Sitemap 与 提交口径 | 当前状态 |
|---|---|---|---|---|
| **Google Search Console** | `https://search.google.com/search-console` | 推荐“网域资源（DNS TXT）”或“网址前缀（`GOOGLE_SITE_VERIFICATION` / 验证 HTML 文件）” | 添加 `https://jichangz.homes/` 后提交 `sitemap.xml`；使用 URL 检查抽检首页、`/brands/guangsuyun/`、`/ai/short-drama/`；**不假定 IndexNow 通知 Google** | `待上线与授权（not-verified）` |
| **Bing Webmaster Tools** | `https://www.bing.com/webmasters` | 导入已验证的 GSC，或使用 `BING_SITE_VERIFICATION`（`msvalidate.01`） / `BingSiteAuth.xml` / DNS CNAME | 提交 `https://jichangz.homes/sitemap.xml`；可按需启用下方 IndexNow 增量通知 | `待上线与授权（not-verified）` |
| **百度搜索资源平台** | `https://ziyuan.baidu.com/` | 站点管理添加 `https://jichangz.homes`，通过 `BAIDU_SITE_VERIFICATION` / 文件或 CNAME 验证 | 根据当下账号实际开通的“普通收录 / Sitemap 提交”配额提交 `https://jichangz.homes/sitemap.xml` | `待确认账号权限与上线` |
| **神马 / UC / 夸克** | 神马站长平台（以当时官方实际开放入口为准） | 仅在平台实际提供 `shenma-site-verification` 时注入 `SHENMA_SITE_VERIFICATION` | 目前本地已实测 `yisouspider` UA 访问返回一致 `200`；不虚构未确认的夸克/UC 提交接口 | `UA兼容已测 / 平台待核实` |

---

## 三、IndexNow 增量推送脚本用法（`scripts/indexnow.mjs`）

- 仓库**绝不存放任何真实或占位 IndexNow Key**；实际推送仅在获准上线后部署 `docs/public/<INDEXNOW_KEY>.txt`（文件内容仅含 `<INDEXNOW_KEY>` 一行纯文本）并设置环境变量启用：

1. **只读预览（默认 `--dry-run`，安全不发出外部请求）**：
   ```bash
   npm run indexnow:dry
   # 或指定隔离生产候选 sitemap 与变更 URL 差集去重验证：
   node scripts/indexnow.mjs --dry-run --verify-key --sitemap .prod-candidate/sitemap.xml --diff https://jichangz.homes/,https://jichangz.homes/brands/guangsuyun/
   ```
2. **正式上线后外部推送前置条件**（当前脚本已显式拦截 `--live` 未授权提交）：
   - 先部署 `https://jichangz.homes/<INDEXNOW_KEY>.txt` 并验证 `curl -I` 返回 `200 text/plain`；
   - 仅针对真实新增、更新或删除的规范 URL 执行推送，切勿反复轰炸全站。

---

## 四、区分“接入/提交成功”与“平台实际收录”

请严格按阶段追踪平台结果，**HTTP 200 与 Sitemap 提交“成功”均不等于页面已被收录或获得 AI 引用**：
`所有权验证成功 → 提交 Sitemap → 平台状态“成功/已发现” → 日志/URL检查确认抓取 → 编入索引（site: / 索引覆盖报告） → 自然排名与 AI 摘要引用`（均需对应阶段真实截图或平台日志作为证据）。
