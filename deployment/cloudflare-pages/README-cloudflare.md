# Cloudflare Pages 备用静态部署指南（V6.0 就绪）

- **构建命令**：`INDEXABLE=true npm run build`（本地默认 `npm run build` 严格维持 `indexable: false`）
- **构建输出目录**：`docs/.vitepress/dist`
- **Node 版本**：仓库根目录 `.node-version`（`22`）及 `package.json` `"engines": { "node": ">=20" }`，实现零 UI 手动配置自动匹配 Node 22。
- **生产 Header、Robots 与重定向**：
  - 生产构建由 `scripts/postbuild.mjs` 自动写入 `deployment/cloudflare-pages/_headers`、`_redirects`（含 `/reviews /brands/ 301`）与 `robots.production.txt`。
  - `_headers` 不对全局 `/*` 下发 `X-Robots-Tag: noindex`，仅在 `/search/*` 与 `/404.html` 上保留 `X-Robots-Tag: noindex, nofollow`，并强制禁用对 `.env` 或源码文件的静态分发（静态构建产物本身不含 `reports/` 与私有数据）。
- **DNS、SSL 与 WAF 注意事项（需 Cloudflare 控制台权限）**：
  - 自定义域名绑定 `jichangz.homes` 后确认 SSL/TLS 为 `Full (strict)` 且开启 Always Use HTTPS；
  - 若使用 `www.jichangz.homes` → `jichangz.homes` 跳转，须通过 Cloudflare Redirect Rules 配置 301（保留原路径与查询参数）；
  - 切勿启用会阻拦 `Googlebot` / `bingbot` / `Baiduspider` / `yisouspider` 正常抓取的 JS Challenge 全站拦截；仅使用 Cloudflare Verified Bots 白名单。
- **回退说明**：在 Cloudflare Pages Deployments 面板可一键回滚至上一个已验证构建，或设置环境变量 `INDEXABLE=false` 立即恢复全站 `noindex`。
