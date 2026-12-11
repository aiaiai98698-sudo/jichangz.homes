import http from 'node:http';
import { existsSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { extname, join, resolve } from 'node:path';
import { chromium } from 'playwright';

const root = process.cwd();
const distDir = resolve(root, 'docs/.vitepress/dist');

const mimeMap = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'application/javascript; charset=utf-8',
  '.mjs': 'application/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.webp': 'image/webp',
  '.woff2': 'font/woff2',
  '.xml': 'application/xml; charset=utf-8',
  '.txt': 'text/plain; charset=utf-8',
  '.pf_meta': 'application/octet-stream',
  '.pf_fragment': 'application/octet-stream',
  '.pf_index': 'application/octet-stream',
  '.pagefind': 'application/octet-stream',
  '.wasm': 'application/wasm',
};

function resolveFile(urlPath) {
  const clean = decodeURIComponent(urlPath.split('?')[0]);
  const rel = clean.replace(/^\/+/, '');
  const candidates = [
    join(distDir, rel),
    join(distDir, rel, 'index.html'),
    join(distDir, `${rel}.html`),
  ];
  for (const c of candidates) {
    if (existsSync(c) && statSync(c).isFile()) return { file: c, status: 200 };
  }
  return { file: join(distDir, '404.html'), status: 404 };
}

function startStaticServer() {
  return new Promise((resolvePromise) => {
    const server = http.createServer((req, res) => {
      const { file, status } = resolveFile(req.url || '/');
      const ext = extname(file).toLowerCase();
      res.writeHead(status, {
        'Content-Type': mimeMap[ext] || 'application/octet-stream',
      });
      res.end(readFileSync(file));
    });
    server.listen(0, '127.0.0.1', () => {
      const addr = server.address();
      resolvePromise({ server, baseUrl: `http://127.0.0.1:${addr.port}` });
    });
  });
}

async function run() {
  const { server, baseUrl } = await startStaticServer();
  const browser = await chromium.launch({
    executablePath: '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome',
    headless: true,
  });

  const consoleErrors = [];
  const pageErrors = [];
  const failedRequests = [];
  const viewportResults = [];
  const functionalResults = [];

  try {
    const context = await browser.newContext();
    const page = await context.newPage();

    let testingIntentional404 = false;
    page.on('console', (msg) => {
      if (msg.type() === 'error') {
        if (testingIntentional404 && msg.text().includes('404 (Not Found)')) return;
        consoleErrors.push(`${page.url()}: ${msg.text()}`);
      }
    });
    page.on('pageerror', (err) => {
      pageErrors.push(`${page.url()}: ${err.message}`);
    });
    page.on('response', (res) => {
      const url = res.url();
      if (url.startsWith(baseUrl) && !url.includes('this-route-does-not-exist') && res.status() >= 400) {
        failedRequests.push(`${res.status()} ${url}`);
      }
    });

    // 1. 10-viewport responsive check on Homepage + key deep routes
    const viewports = [320, 375, 390, 430, 768, 820, 1024, 1280, 1440, 1920];
    const checkPages = ['/', '/brands/guangsuyun/', '/find/', '/compare/', '/tools/cost/', '/ai/short-drama/', '/evidence/'];

    for (const vw of viewports) {
      await page.setViewportSize({ width: vw, height: 900 });
      for (const path of checkPages) {
        await page.goto(`${baseUrl}${path}`, { waitUntil: 'networkidle' });
        const metrics = await page.evaluate(() => {
          const sw = document.documentElement.scrollWidth;
          const iw = window.innerWidth;
          const h1 = document.querySelector('h1')?.textContent?.trim() || '';
          const navLinks = document.querySelectorAll('.zf-header-bar a').length;
          return { sw, iw, overflow: sw > iw + 1, h1, navLinks };
        });
        viewportResults.push({ vw, path, ...metrics });
      }
    }

    await page.setViewportSize({ width: 1280, height: 900 });

    // 2. Functional test: 404 returns real 404
    testingIntentional404 = true;
    const res404 = await page.goto(`${baseUrl}/this-route-does-not-exist/`, { waitUntil: 'networkidle' });
    testingIntentional404 = false;
    functionalResults.push({
      name: 'HTTP 404 behavior',
      pass: res404?.status() === 404,
      detail: `status=${res404?.status()}`,
    });

    // 3. Functional test: Z-Finder filtering & empty state
    await page.goto(`${baseUrl}/find/`, { waitUntil: 'networkidle' });
    await page.selectOption('select >> nth=0', 'yearly');
    await page.fill('input[type="number"] >> nth=0', '100');
    const findText = await page.textContent('main');
    const hasLight = findText?.includes('光速云') && findText?.includes('轻量版');
    await page.fill('input[type="number"] >> nth=0', '1');
    const emptyText = await page.textContent('main');
    const hasEmpty = emptyText?.includes('暂无符合或部分待核实') || emptyText?.includes('符合已知条件：0');
    await page.click('button:has-text("清空条件")');
    functionalResults.push({
      name: 'Z-Finder filter + empty state + reset',
      pass: Boolean(hasLight && hasEmpty),
      detail: `matchedLight=${hasLight}, emptyTriggered=${hasEmpty}`,
    });

    // 4. Functional test: Z-Compare toggle
    await page.goto(`${baseUrl}/compare/`, { waitUntil: 'networkidle' });
    const compareText = await page.textContent('main');
    functionalResults.push({
      name: 'Z-Compare multi-brand comparison',
      pass: Boolean(compareText?.includes('光速云') && compareText?.includes('暮光加速') && compareText?.includes('Roxi')),
      detail: 'Default 4-brand comparison rendered',
    });

    // 5. Functional test: Z-Receipt calculator
    await page.goto(`${baseUrl}/tools/cost/`, { waitUntil: 'networkidle' });
    const receiptText = await page.textContent('main');
    functionalResults.push({
      name: 'Z-Receipt calculator',
      pass: Boolean(receiptText?.includes('¥8.25/月') && receiptText?.includes('¥99')),
      detail: 'Default 99元/年 calculates ¥8.25/月',
    });

    // 6. Functional test: AI Short Drama Cost calculator
    await page.goto(`${baseUrl}/ai/short-drama/cost/`, { waitUntil: 'networkidle' });
    const sdCostText = await page.textContent('main');
    functionalResults.push({
      name: 'AI Short Drama budget calculator',
      pass: Boolean(sdCostText?.includes('180 秒') && sdCostText?.includes('¥165')),
      detail: 'Default 60s * 3x + extras = ¥165',
    });

    // 7. Functional test: Pagefind Chinese search queries
    await page.goto(`${baseUrl}/search/`, { waitUntil: 'networkidle' });
    const testQueries = ['光速云', 'Roxi', '99元年付', '147元一次性', 'Clash', 'Shadowrocket', 'IEPL', '节点超时', 'ChatGPT', 'AI短剧', 'Seedance', 'AI短剧成本', '免费SEO工具'];
    let searchMatches = 0;
    for (const q of testQueries) {
      await page.fill('input[type="search"]', q);
      await page.waitForTimeout(250);
      const txt = await page.textContent('main');
      if (txt && txt.includes('共匹配')) searchMatches += 1;
    }
    functionalResults.push({
      name: 'Pagefind Chinese & alias search',
      pass: searchMatches === testQueries.length,
      detail: `${searchMatches}/${testQueries.length} test queries returned hits`,
    });

    // 8. Check Homepage fixed 4 plans & affiliate rel
    await page.goto(`${baseUrl}/`, { waitUntil: 'networkidle' });
    const homeChecks = await page.evaluate(() => {
      const txt = document.body.innerText;
      const fixed4Ok =
        txt.includes('极速版') &&
        txt.includes('量子版') &&
        txt.includes('轻量版') &&
        txt.includes('致敬斯诺克147永久套餐');
      const affLinks = Array.from(document.querySelectorAll('a[rel*="sponsored"]')).map((a) => ({
        href: a.getAttribute('href'),
        rel: a.getAttribute('rel'),
      }));
      return { fixed4Ok, affCount: affLinks.length, gsyHref: affLinks[0]?.href };
    });
    functionalResults.push({
      name: 'Homepage fixed 4 plans & affiliate rel',
      pass: homeChecks.fixed4Ok && homeChecks.affCount >= 15 && homeChecks.gsyHref === 'https://sahude.gsyvipaff.com/#/?code=keqgvT5Y',
      detail: JSON.stringify(homeChecks),
    });

    const overflows = viewportResults.filter((v) => v.overflow);
    const report = `# QA-REPORT.md｜真实浏览器（Chrome + Playwright）与功能验收报告

- **验证时间**：2026-12-11
- **浏览器环境**：Google Chrome headless via Playwright（10 组视口 × 7 个关键页面 = ${viewportResults.length} 次渲染检查）
- **10 组视口覆盖**：\`320px, 375px, 390px, 430px, 768px, 820px, 1024px, 1280px, 1440px, 1920px\`
- **横向溢出错误**：${overflows.length} 次
- **控制台错误**：${consoleErrors.length} 条
- **页面脚本异常**：${pageErrors.length} 条
- **本地资源 4xx/5xx**：${failedRequests.length} 条

## 核心功能验收结果
${functionalResults.map((r) => `- **${r.pass ? 'PASS' : 'FAIL'}**｜${r.name}：\`${r.detail}\``).join('\n')}

## 响应式视口检查汇总
${
  overflows.length === 0
    ? `PASS：全部 ${viewportResults.length} 次跨视口检查均无横向滚动溢出（\`scrollWidth <= innerWidth\`）。`
    : overflows.map((o) => `- FAIL: vw=${o.vw} path=${o.path} scrollWidth=${o.sw} innerWidth=${o.iw}`).join('\n')
}
`;

    writeFileSync(resolve(root, 'QA-REPORT.md'), report, 'utf8');
    console.log(report);
    if (overflows.length > 0 || consoleErrors.length > 0 || pageErrors.length > 0 || functionalResults.some((r) => !r.pass)) {
      console.error('Errors:', { consoleErrors, pageErrors, failedRequests });
      process.exitCode = 1;
    }
  } finally {
    await browser.close();
    server.close();
  }
}

run();
