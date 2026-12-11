import { defineConfig, type HeadConfig } from 'vitepress';
import { existsSync, readFileSync, statSync } from 'node:fs';
import { resolve } from 'node:path';

const SITE_URL = 'https://jichangz.homes';
const SITE_NAME = '找机场 ZhaoJichang';

// Load affiliate registry so any raw/Markdown affiliate link always emits nofollow sponsored
const ROOT_DIR = resolve(__dirname, '../..');
const DOCS_DIR = resolve(ROOT_DIR, 'docs');
let affiliateLinksSet = new Set<string>();
try {
  const rawAff = JSON.parse(readFileSync(resolve(ROOT_DIR, 'data/affiliate-links.json'), 'utf8')) as Array<{
    url?: string;
  }>;
  rawAff.forEach((entry) => {
    if (entry.url && /^https?:\/\//i.test(entry.url)) {
      affiliateLinksSet.add(entry.url.replace(/\/$/, ''));
    }
  });
} catch {
  affiliateLinksSet = new Set<string>();
}

function isAffiliateHref(href: string): boolean {
  const clean = href.trim().replace(/\/$/, '');
  if (affiliateLinksSet.has(clean)) return true;
  if (/gsyvipaff\.com|roxi123\.us/i.test(clean)) return true;
  for (const aff of affiliateLinksSet) {
    if (aff.length > 12 && (clean.startsWith(aff) || aff.startsWith(clean))) return true;
  }
  return false;
}

const pageLastmodCache = new Map<string, string>();
function getPageLastmod(sitemapUrl: string): string | undefined {
  const clean = sitemapUrl.replace(/^\//, '').replace(/\/$/, '');
  if (pageLastmodCache.has(clean)) return pageLastmodCache.get(clean);
  const candidates = clean
    ? [resolve(DOCS_DIR, `${clean}/index.md`), resolve(DOCS_DIR, `${clean}.md`)]
    : [resolve(DOCS_DIR, 'index.md')];
  for (const fp of candidates) {
    if (existsSync(fp)) {
      const head = readFileSync(fp, 'utf8').slice(0, 600);
      const m = head.match(/^updatedAt:\s*([0-9]{4}-[0-9]{2}-[0-9]{2})/m);
      if (m) {
        pageLastmodCache.set(clean, m[1]);
        return m[1];
      }
      const st = statSync(fp);
      const iso = st.mtime.toISOString().slice(0, 10);
      pageLastmodCache.set(clean, iso);
      return iso;
    }
  }
  return undefined;
}

function stripMdPlain(txt: string): string {
  return txt
    .replace(/\[([^\]]+)\]\([^)]+\)/g, '$1')
    .replace(/`([^`]+)`/g, '$1')
    .replace(/\*\*([^*]+)\*\*/g, '$1')
    .replace(/\*([^*]+)\*/g, '$1')
    .replace(/<[^>]+>/g, '')
    .replace(/\s+/g, ' ')
    .trim();
}

function extractFaqPairs(relativePath: string): Array<{ question: string; answer: string }> {
  const fp = resolve(DOCS_DIR, relativePath);
  if (!existsSync(fp)) return [];
  const raw = readFileSync(fp, 'utf8');
  const lines = raw.split(/\r?\n/);
  let inFaqSection = false;
  let currentQ = '';
  let currentAns: string[] = [];
  const out: Array<{ question: string; answer: string }> = [];

  const flush = () => {
    if (currentQ && currentAns.length) {
      const a = stripMdPlain(currentAns.join(' '));
      if (a && !a.startsWith('|')) {
        out.push({ question: stripMdPlain(currentQ), answer: a });
      }
    }
    currentQ = '';
    currentAns = [];
  };

  for (const line of lines) {
    if (/^##\s+/.test(line)) {
      flush();
      inFaqSection = /问答|FAQ|常见问题|AEO/i.test(line);
      continue;
    }
    if (!inFaqSection) continue;
    const qm = line.match(/^###\s+(.+)/);
    if (qm) {
      flush();
      currentQ = qm[1].trim();
    } else if (currentQ) {
      const t = line.trim();
      if (t) currentAns.push(t);
    }
  }
  flush();
  return out.slice(0, 15);
}

/**
 * Public indexing is ON by default (process.env.INDEXABLE !== 'false') per site-launch-defaults
 * and explicit user authorization. Pass INDEXABLE=false for private staging builds.
 */
const isIndexable = process.env.INDEXABLE !== 'false';

/**
 * Env-gated webmaster ownership verification tags (V6.0 §09 / site-launch-defaults).
 * Emits zero placeholder tokens when unset.
 */
const webmasterVerifications: HeadConfig[] = (
  [
    ['google-site-verification', process.env.GOOGLE_SITE_VERIFICATION || process.env.SITE_VERIFY_GOOGLE],
    ['msvalidate.01', process.env.BING_SITE_VERIFICATION || process.env.SITE_VERIFY_BING],
    ['baidu-site-verification', process.env.BAIDU_SITE_VERIFICATION || process.env.SITE_VERIFY_BAIDU],
    ['shenma-site-verification', process.env.SHENMA_SITE_VERIFICATION || process.env.SITE_VERIFY_SHENMA],
  ] as const
)
  .filter(([, val]) => Boolean(val && val.trim()))
  .map(([name, val]) => ['meta', { name, content: val!.trim() }] as HeadConfig);

export default defineConfig({
  lang: 'zh-CN',
  title: '找机场｜ZhaoJichang',
  description:
    '找机场是中文机场推荐与消费决策门户，提供品牌深度评测、套餐价格、机场排行榜、客户端知识、网络技术、AI工具及免费资源，通过真实资料、需求筛选与消费比较帮助用户了解网络服务及购买条件。',
  cleanUrls: true,
  lastUpdated: false,

  vite: {
    build: {
      chunkSizeWarningLimit: 650,
      rollupOptions: {
        output: {
          manualChunks(id) {
            if (id.includes('/data/ai-tools.json') || id.includes('/data/free-resources.json')) {
              return 'data-ai-resources';
            }
            if (id.includes('/data/short-drama')) {
              return 'data-short-drama';
            }
            if (id.includes('/data/clients.json') || id.includes('/data/network-entities.json')) {
              return 'data-clients-network';
            }
            if (id.includes('/data/plans.json') || id.includes('/data/brands.json')) {
              return 'data-brands-plans';
            }
          },
        },
      },
    },
  },

  markdown: {
    config(md) {
      const defaultRender =
        md.renderer.rules.link_open ||
        ((tokens, idx, options, _env, self) => self.renderToken(tokens, idx, options));
      md.renderer.rules.link_open = (tokens, idx, options, env, self) => {
        const token = tokens[idx];
        const href = token.attrGet('href') || '';
        if (/^https?:\/\//i.test(href) && !href.startsWith(SITE_URL)) {
          token.attrSet('target', '_blank');
          const curRel = token.attrGet('rel') || '';
          if (isAffiliateHref(href)) {
            token.attrSet('rel', 'nofollow sponsored noopener noreferrer');
          } else if (!curRel.includes('sponsored')) {
            token.attrSet('rel', 'noopener noreferrer');
          }
        }
        return defaultRender(tokens, idx, options, env, self);
      };
    },
  },

  head: [
    ...webmasterVerifications,
    ['link', { rel: 'icon', type: 'image/svg+xml', href: '/images/favicon.svg' }],
    ['meta', { name: 'theme-color', content: '#343B72' }],
    ['meta', { property: 'og:site_name', content: SITE_NAME }],
    ['meta', { property: 'og:type', content: 'website' }],
    ['meta', { property: 'og:image', content: `${SITE_URL}/images/og-cover.png` }],
    ['meta', { property: 'og:image:width', content: '1200' }],
    ['meta', { property: 'og:image:height', content: '630' }],
    ['meta', { name: 'twitter:card', content: 'summary_large_image' }],
    ['meta', { name: 'twitter:image', content: `${SITE_URL}/images/og-cover.png` }],
  ],

  sitemap: isIndexable
    ? {
        hostname: SITE_URL,
        transformItems: (items) =>
          items
            .filter((item) => {
              const url = item.url || '';
              if (
                url.includes('404') ||
                url.startsWith('search') ||
                url.startsWith('/search') ||
                url.startsWith('reviews') ||
                url.startsWith('/reviews')
              ) {
                return false;
              }
              return true;
            })
            .map((item) => {
              const lm = getPageLastmod(item.url || '');
              return lm ? { ...item, lastmod: lm } : item;
            }),
      }
    : undefined,

  themeConfig: {
    logo: '/images/logo.svg',
    siteTitle: false,
    nav: [
      { text: '机场推荐', link: '/recommend/' },
      { text: '找套餐', link: '/pricing/' },
      { text: '品牌研究', link: '/brands/' },
      { text: '使用指南', link: '/guides/' },
      { text: 'AI与创作', link: '/ai/' },
      { text: '免费资源', link: '/resources/' },
      { text: '数据与工具', link: '/research/' },
    ],
  },

  transformHead({ pageData }) {
    const heads: HeadConfig[] = [];
    const relPath = pageData.relativePath
      .replace(/(^|\/)index\.md$/, '$1')
      .replace(/\.md$/, '');
    const cleanPath = relPath === '' ? '/' : `/${relPath.replace(/\/$/, '')}/`;
    const canonicalUrl = `${SITE_URL}${cleanPath}`;

    heads.push(['link', { rel: 'canonical', href: canonicalUrl }]);
    heads.push(['meta', { property: 'og:url', content: canonicalUrl }]);
    heads.push(['meta', { property: 'og:title', content: pageData.title || SITE_NAME }]);
    if (pageData.description) {
      heads.push(['meta', { property: 'og:description', content: pageData.description }]);
    }

    const forceNoIndex =
      !isIndexable ||
      pageData.frontmatter?.noindex === true ||
      cleanPath === '/search/' ||
      cleanPath.includes('404');

    heads.push([
      'meta',
      {
        name: 'robots',
        content: forceNoIndex ? 'noindex, nofollow' : 'index, follow',
      },
    ]);

    // Build structured JSON-LD matched to visible page role
    const schemas: Record<string, unknown>[] = [];
    if (cleanPath === '/') {
      schemas.push({
        '@context': 'https://schema.org',
        '@type': 'Organization',
        name: SITE_NAME,
        url: SITE_URL,
        logo: `${SITE_URL}/images/mark.svg`,
        sameAs: ['https://t.me/XXFF555333'],
      });
      schemas.push({
        '@context': 'https://schema.org',
        '@type': 'WebSite',
        name: SITE_NAME,
        url: SITE_URL,
        inLanguage: 'zh-CN',
        description:
          '中文机场发现与消费决策门户：找机场，不靠猜。',
      });
    } else if (!cleanPath.includes('404')) {
      const segments = cleanPath.split('/').filter(Boolean);
      const itemListElement = [
        { '@type': 'ListItem', position: 1, name: '首页', item: `${SITE_URL}/` },
        ...segments.map((seg, idx) => ({
          '@type': 'ListItem',
          position: idx + 2,
          name: idx === segments.length - 1 ? pageData.title || seg : seg,
          item: `${SITE_URL}/${segments.slice(0, idx + 1).join('/')}/`,
        })),
      ];
      schemas.push({
        '@context': 'https://schema.org',
        '@type': 'BreadcrumbList',
        itemListElement,
      });

      const schemaType = (pageData.frontmatter?.schemaType as string) || 'Article';
      schemas.push({
        '@context': 'https://schema.org',
        '@type': schemaType,
        headline: pageData.title,
        description: pageData.description,
        mainEntityOfPage: canonicalUrl,
        inLanguage: 'zh-CN',
        dateModified: (pageData.frontmatter?.updatedAt as string) || '2026-12-11',
        publisher: {
          '@type': 'Organization',
          name: SITE_NAME,
          url: SITE_URL,
        },
      });

      const faqPairs = extractFaqPairs(pageData.relativePath);
      if (faqPairs.length > 0) {
        schemas.push({
          '@context': 'https://schema.org',
          '@type': 'FAQPage',
          mainEntity: faqPairs.map((qa) => ({
            '@type': 'Question',
            name: qa.question,
            acceptedAnswer: {
              '@type': 'Answer',
              text: qa.answer,
            },
          })),
        });
      }
    }

    if (schemas.length > 0) {
      heads.push([
        'script',
        { type: 'application/ld+json' },
        JSON.stringify(schemas),
      ]);
    }

    return heads;
  },
});
