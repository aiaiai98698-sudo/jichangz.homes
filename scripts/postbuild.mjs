import { existsSync, readFileSync, writeFileSync, copyFileSync } from 'node:fs';
import { resolve } from 'node:path';

const root = process.cwd();
const distDir = resolve(root, 'docs/.vitepress/dist');
const dataDir = resolve(root, 'data');
const deployCfDir = resolve(root, 'deployment/cloudflare-pages');
const isIndexable = process.env.INDEXABLE !== 'false';

// 1. Apply environment-appropriate robots.txt & _headers
if (isIndexable) {
  copyFileSync(resolve(deployCfDir, 'robots.production.txt'), resolve(distDir, 'robots.txt'));
  copyFileSync(resolve(deployCfDir, '_headers'), resolve(distDir, '_headers'));
  copyFileSync(resolve(deployCfDir, '_redirects'), resolve(distDir, '_redirects'));
} else {
  writeFileSync(resolve(distDir, 'robots.txt'), 'User-agent: *\nDisallow: /\n', 'utf8');
  writeFileSync(
    resolve(distDir, '_headers'),
    '/*\n  X-Frame-Options: SAMEORIGIN\n  X-Content-Type-Options: nosniff\n  X-Robots-Tag: noindex, nofollow\n',
    'utf8'
  );
}

// 2. Generate lightweight valid RSS feed (/rss.xml) from brand + pillar entries
const brands = JSON.parse(readFileSync(resolve(dataDir, 'brands.json'), 'utf8'));
const items = [
  {
    title: '光速云旗舰评测：七档套餐、IEPL/IPLC与三重证据审计',
    link: 'https://jichangz.homes/brands/guangsuyun/',
    desc: '详述光速云7档套餐、2026-08-11测速截图与历史记录边界。',
    pubDate: 'Fri, 11 Dec 2026 06:00:00 +0800',
  },
  {
    title: 'Z-Finder 机场需求查找工作台',
    link: 'https://jichangz.homes/find/',
    desc: '按预算、周期、流量与系统筛选231条套餐记录。',
    pubDate: 'Fri, 11 Dec 2026 06:00:00 +0800',
  },
  {
    title: 'AI短剧与AI漫剧制作大全（40款工具与成本预算工具）',
    link: 'https://jichangz.homes/ai/short-drama/',
    desc: '六大工具分类、九步制作流程、预算计算器与版权核查。',
    pubDate: 'Fri, 11 Dec 2026 06:00:00 +0800',
  },
  ...brands.slice(1, 10).map((b) => ({
    title: `${b.name} 品牌档案与套餐价格研究`,
    link: `https://jichangz.homes${b.canonicalUrl}`,
    desc: b.researchFocus,
    pubDate: 'Fri, 11 Dec 2026 06:00:00 +0800',
  })),
];

const rssXml = `<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
  <channel>
    <title>找机场 ZhaoJichang</title>
    <link>https://jichangz.homes/</link>
    <description>找机场，不靠猜 — 中文机场发现与消费决策门户</description>
    <language>zh-CN</language>
    ${items
      .map(
        (it) => `<item>
      <title><![CDATA[${it.title}]]></title>
      <link>${it.link}</link>
      <guid>${it.link}</guid>
      <description><![CDATA[${it.desc}]]></description>
      <pubDate>${it.pubDate}</pubDate>
    </item>`
      )
      .join('\n    ')}
  </channel>
</rss>
`;
writeFileSync(resolve(distDir, 'rss.xml'), rssXml, 'utf8');

console.log(`postbuild complete (indexable=${isIndexable}, rss=${existsSync(resolve(distDir, 'rss.xml'))})`);
