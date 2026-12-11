import { readdirSync, readFileSync, statSync, writeFileSync, existsSync } from 'node:fs';
import { join, relative } from 'node:path';

const root = process.cwd();
const distDir = join(root, 'docs/.vitepress/dist');
const isIndexable = process.env.INDEXABLE !== 'false';

function walkHtml(dir) {
  const out = [];
  for (const entry of readdirSync(dir)) {
    const p = join(dir, entry);
    const st = statSync(p);
    if (st.isDirectory()) {
      out.push(...walkHtml(p));
    } else if (entry.endsWith('.html')) {
      out.push(p);
    }
  }
  return out;
}

const htmlFiles = walkHtml(distDir);
const findings = [];
let checkedPages = 0;

const forbiddenLeakTerms = ['jichangz.blog', 'jichangs.homes', 'jichangl.homes'];
const titleSet = new Map();

for (const file of htmlFiles) {
  const rel = relative(distDir, file);
  const html = readFileSync(file, 'utf8');
  checkedPages += 1;

  // Extract main body or full HTML checks
  const titleMatch = html.match(/<title>([^<]+)<\/title>/i);
  const title = titleMatch ? titleMatch[1].trim() : '';
  if (!title) {
    findings.push({ id: `SEO-TITLE-${rel}`, severity: 'P0', file: rel, msg: 'Missing <title>' });
  } else if (!rel.includes('404')) {
    if (titleSet.has(title)) {
      findings.push({
        id: `SEO-DUP-TITLE-${rel}`,
        severity: 'P1',
        file: rel,
        msg: `Duplicate title with ${titleSet.get(title)}: "${title}"`,
      });
    } else {
      titleSet.set(title, rel);
    }
  }

  if (!rel.includes('404')) {
    const descMatch = html.match(/<meta name="description" content="([^"]*)"/i);
    if (!descMatch || !descMatch[1].trim()) {
      findings.push({ id: `SEO-DESC-${rel}`, severity: 'P1', file: rel, msg: 'Missing meta description' });
    }
    const canonMatch = html.match(/<link rel="canonical" href="([^"]+)"/i);
    if (!canonMatch || !canonMatch[1].startsWith('https://jichangz.homes/')) {
      findings.push({ id: `SEO-CANON-${rel}`, severity: 'P0', file: rel, msg: 'Invalid or missing canonical URL' });
    }
  }

  // H1 check
  const h1Matches = html.match(/<h1[\s>]/gi) || [];
  if (!rel.includes('404') && h1Matches.length !== 1) {
    findings.push({
      id: `SEO-H1-${rel}`,
      severity: 'P1',
      file: rel,
      msg: `Expected 1 <h1>, found ${h1Matches.length}`,
    });
  }

  // Duplicate H2 check
  const h2Texts = Array.from(html.matchAll(/<h2[^>]*>([\s\S]*?)<\/h2>/gi)).map((m) =>
    m[1].replace(/<[^>]+>/g, '').trim()
  );
  const seenH2 = new Set();
  for (const h2 of h2Texts) {
    if (h2 && seenH2.has(h2)) {
      findings.push({
        id: `SEO-DUP-H2-${rel}`,
        severity: 'P2',
        file: rel,
        msg: `Duplicate <h2>: "${h2}"`,
      });
    }
    seenH2.add(h2);
  }

  // Unparsed ** markdown bold & accidental escaped HTML code blocks check inside rendered doc
  const docBodyMatch = html.match(/<main[^>]*>([\s\S]*?)<\/main>/i);
  const docBody = docBodyMatch ? docBodyMatch[1] : html;
  const visibleText = docBody.replace(/<script[\s\S]*?<\/script>/gi, '').replace(/<style[\s\S]*?<\/style>/gi, '');
  if (/\*\*[^*\n]{2,40}\*\*/.test(visibleText.replace(/<[^>]+>/g, ' '))) {
    findings.push({
      id: `MD-BOLD-${rel}`,
      severity: 'P1',
      file: rel,
      msg: 'Potential unparsed ** markdown bold detected in rendered text',
    });
  }
  const preBlocks = Array.from(docBody.matchAll(/<pre[\s\S]*?<\/pre>/gi));
  for (const pb of preBlocks) {
    if (/&lt;(?:div|article|section)\b/i.test(pb[0])) {
      findings.push({
        id: `MD-HTML-BLOCK-${rel}`,
        severity: 'P0',
        file: rel,
        msg: 'Accidental escaped HTML block inside <pre> code block',
      });
    }
  }

  // Dynamic robots meta check matching INDEXABLE switch
  const robotsMatch = html.match(/<meta name="robots" content="([^"]+)"/i);
  const mustNoIndex = !isIndexable || rel.includes('404') || rel === 'search/index.html';
  if (mustNoIndex) {
    if (!robotsMatch || !robotsMatch[1].includes('noindex')) {
      findings.push({
        id: `META-NOINDEX-${rel}`,
        severity: 'P0',
        file: rel,
        msg: 'Page expected noindex meta tag',
      });
    }
  } else {
    if (!robotsMatch || !robotsMatch[1].includes('index, follow')) {
      findings.push({
        id: `PROD-INDEX-${rel}`,
        severity: 'P0',
        file: rel,
        msg: 'Public production page missing index, follow meta tag',
      });
    }
  }

  // Forbidden domain leak & local path check
  for (const term of forbiddenLeakTerms) {
    if (html.includes(term)) {
      findings.push({
        id: `LEAK-DOMAIN-${rel}`,
        severity: 'P0',
        file: rel,
        msg: `Contains forbidden external project domain: ${term}`,
      });
    }
  }
  if (/\/Users\/[a-zA-Z0-9._-]+/.test(html)) {
    findings.push({
      id: `LEAK-PATH-${rel}`,
      severity: 'P0',
      file: rel,
      msg: 'Contains machine-local /Users/ path',
    });
  }

  // JSON-LD check
  const ldMatches = Array.from(html.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/gi));
  for (const ld of ldMatches) {
    try {
      JSON.parse(ld[1]);
    } catch {
      findings.push({
        id: `JSONLD-PARSE-${rel}`,
        severity: 'P1',
        file: rel,
        msg: 'Invalid JSON-LD block',
      });
    }
  }
}

// Check robots.txt, rss.xml, pagefind
const robotsTxt = existsSync(join(distDir, 'robots.txt')) ? readFileSync(join(distDir, 'robots.txt'), 'utf8') : '';
const pagefindJs = existsSync(join(distDir, 'pagefind/pagefind.js'));
const rssExists = existsSync(join(distDir, 'rss.xml'));
const sitemapExists = existsSync(join(distDir, 'sitemap.xml'));

if (!isIndexable && !robotsTxt.includes('Disallow: /')) {
  findings.push({ id: 'ROBOTS-DEV', severity: 'P0', file: 'robots.txt', msg: 'Staging robots.txt does not Disallow: /' });
}
if (isIndexable) {
  if (!robotsTxt.includes('Allow: /') || !robotsTxt.includes('Sitemap: https://jichangz.homes/sitemap.xml')) {
    findings.push({ id: 'ROBOTS-PROD', severity: 'P0', file: 'robots.txt', msg: 'Production robots.txt missing Allow: / or Sitemap declaration' });
  }
  if (!sitemapExists) {
    findings.push({ id: 'SITEMAP-MISSING', severity: 'P0', file: 'sitemap.xml', msg: 'Production build missing sitemap.xml' });
  }
}
if (!pagefindJs) {
  findings.push({ id: 'PAGEFIND-MISSING', severity: 'P1', file: 'pagefind/pagefind.js', msg: 'Pagefind index missing' });
}
if (!rssExists) {
  findings.push({ id: 'RSS-MISSING', severity: 'P2', file: 'rss.xml', msg: 'RSS feed missing' });
}

const p0 = findings.filter((f) => f.severity === 'P0').length;
const p1 = findings.filter((f) => f.severity === 'P1').length;
const p2 = findings.filter((f) => f.severity === 'P2').length;

const report = `# SEO-AUDIT.md｜全站构建产物技术审计报告

- **审计时间**：2026-12-11
- **构建模式**：\`INDEXABLE=${isIndexable}\`（${isIndexable ? '公网生产索引已开启：公开页 index, follow；/search/ 与 404.html 维持 noindex' : '暂存锁定状态：全站输出 noindex'}）
- **扫描静态 HTML 页面数**：${checkedPages}
- **Sitemap 状态**：${isIndexable ? (sitemapExists ? 'PASS (已生成 /sitemap.xml)' : 'FAIL') : 'N/A (noindex 模式不输出)'}
- **Pagefind 索引状态**：${pagefindJs ? 'PASS (已生成 /pagefind/pagefind.js)' : 'FAIL'}
- **RSS 订阅源状态**：${rssExists ? 'PASS (已生成 /rss.xml)' : 'FAIL'}
- **Robots 状态**：\`${robotsTxt.trim().replace(/\n/g, ' | ')}\`
- **问题统计**：P0=${p0} · P1=${p1} · P2=${p2}

## 检查明细
${
  findings.length === 0
    ? 'PASS：所有已检查页面在 Title、Meta Description、单 H1、Canonical、JSON-LD、零本机路径泄露、零旧项目域名泄露及环境匹配索引策略上均通过自动校验。'
    : findings.map((f) => `- [${f.severity}] \`${f.id}\` (${f.file}): ${f.msg}`).join('\n')
}
`;

writeFileSync(join(root, 'SEO-AUDIT.md'), report, 'utf8');
console.log(`SEO audit finished: ${checkedPages} pages, P0=${p0}, P1=${p1}, P2=${p2}`);
if (p0 > 0) process.exit(1);
