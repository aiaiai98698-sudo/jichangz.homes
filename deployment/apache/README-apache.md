# Apache 静态部署指南（首选部署方案 · V6.0 就绪）

1. **构建产物目录**：
   - 开发/本地预览（默认 `indexable: false`）：`npm run build`
   - **仅获正式上线授权后**使用：`INDEXABLE=true npm run build`，生成完整生产静态产物 `docs/.vitepress/dist/`（含 `sitemap.xml`、生产 `robots.txt`、`rss.xml` 与 `pagefind/`）。
   - 若同时启用环境变量站长验证码：`GOOGLE_SITE_VERIFICATION=... BING_SITE_VERIFICATION=... BAIDU_SITE_VERIFICATION=... SHENMA_SITE_VERIFICATION=... INDEXABLE=true npm run build`。
2. **拷贝配置与安全放行切换**：
   - 将本目录下的 `.htaccess` 部署到站点 `DocumentRoot`（即 `docs/.vitepress/dist/.htaccess`），配套参考 `vhost.conf`。
   - **关键切换（上线前）**：移除 `.htaccess` 中开发守卫行 `Header always set X-Robots-Tag "noindex, nofollow"`，**务必保留**下方 `<If "%{REQUEST_URI} =~ m#^/(search(/.*)?|404\.html)$#">` 局部规则，保证 `/search/` 与 `/404.html` 永不漏出索引。
3. **必备 Apache 模块与路径核验**：
   - `DocumentRoot` 指向静态构建目录，禁止上传源码、`data/`、`research/`、`reports/` 或私有笔记。
   - `AllowOverride All`（或把 `.htaccess` 规则直接合并进 `vhost.conf`），启用 `mod_rewrite`、`mod_headers`、`mod_expires`、`mod_deflate`、`mod_mime`。
   - `.htaccess` 已内置 `/reviews/` → `/brands/` `301` 永久跳转，以及强 HTTPS 与规范主域 `https://jichangz.homes` 跳转。
4. **上线后只读验收命令（获准部署后执行）**：
   - `curl -I https://jichangz.homes/`（预期 `200`，`X-Robots-Tag` 不含 `noindex`）
   - `curl -I https://jichangz.homes/robots.txt`（预期 `200 text/plain`）
   - `curl -I https://jichangz.homes/sitemap.xml`（预期 `200 application/xml`）
   - `curl -I https://jichangz.homes/search/`（预期 `200`，含 `X-Robots-Tag: noindex, nofollow`）
   - `curl -I https://jichangz.homes/reviews/`（预期 `301 -> https://jichangz.homes/brands/`）
   - `curl -I https://jichangz.homes/non-existent-v6-check/`（预期真实 HTTP `404`）
   - `curl -I https://jichangz.homes/pagefind/pagefind.js`（预期 `200 application/javascript`）
5. **回退说明**：若上线发现异常响应头或索引泄漏，立即恢复全局 `Header always set X-Robots-Tag "noindex, nofollow"` 或切回 `robots.txt` `Disallow: /`。
