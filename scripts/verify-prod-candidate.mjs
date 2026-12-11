#!/usr/bin/env node
/**
 * Isolated production-candidate verification script.
 * Builds INDEXABLE=true into .prod-candidate/ without modifying the default
 * development dist (docs/.vitepress/dist remains indexable: false).
 */

import { execSync } from 'node:child_process';
import { copyFileSync, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs';
import { resolve } from 'node:path';

const root = process.cwd();
const prodOut = resolve(root, '.prod-candidate');
const deployCf = resolve(root, 'deployment/cloudflare-pages');

if (existsSync(prodOut)) rmSync(prodOut, { recursive: true, force: true });
mkdirSync(prodOut, { recursive: true });

console.log('Building isolated production candidate into .prod-candidate/ (INDEXABLE=true)...');
execSync(`npx vitepress build docs --outDir "${prodOut}"`, {
  cwd: root,
  env: { ...process.env, INDEXABLE: 'true' },
  stdio: 'inherit',
});

copyFileSync(resolve(deployCf, 'robots.production.txt'), resolve(prodOut, 'robots.txt'));
copyFileSync(resolve(deployCf, '_headers'), resolve(prodOut, '_headers'));
if (existsSync(resolve(deployCf, '_redirects'))) {
  copyFileSync(resolve(deployCf, '_redirects'), resolve(prodOut, '_redirects'));
}

const sitemapFile = resolve(prodOut, 'sitemap.xml');
const robotsFile = resolve(prodOut, 'robots.txt');
const headersFile = resolve(prodOut, '_headers');

if (!existsSync(sitemapFile)) {
  throw new Error('Production candidate missing sitemap.xml');
}
const sitemapXml = readFileSync(sitemapFile, 'utf8');
const locs = Array.from(sitemapXml.matchAll(/<loc>([^<]+)<\/loc>/g)).map((m) => m[1]);
const lastmods = Array.from(sitemapXml.matchAll(/<lastmod>([^<]+)<\/lastmod>/g)).map((m) => m[1]);
const hasSearchInSitemap = locs.some((u) => u.includes('/search'));
const has404InSitemap = locs.some((u) => u.includes('404'));
const hasReviewsInSitemap = locs.some((u) => u.includes('/reviews'));
if (hasSearchInSitemap || has404InSitemap || hasReviewsInSitemap) {
  throw new Error(`Sitemap leaked excluded routes: search=${hasSearchInSitemap}, 404=${has404InSitemap}, reviews=${hasReviewsInSitemap}`);
}
if (lastmods.length !== locs.length) {
  throw new Error(`Sitemap missing per-URL <lastmod>: ${lastmods.length}/${locs.length}`);
}
if (!existsSync(resolve(prodOut, 'images/og-cover.png'))) {
  throw new Error('Production candidate missing images/og-cover.png');
}

const homeHtml = readFileSync(resolve(prodOut, 'index.html'), 'utf8');
if (!homeHtml.includes('content="index, follow"')) {
  throw new Error('Production candidate homepage missing index, follow meta tag');
}
const searchHtml = readFileSync(resolve(prodOut, 'search/index.html'), 'utf8');
if (!searchHtml.includes('content="noindex, nofollow"')) {
  throw new Error('Production candidate /search/ must remain noindex, nofollow');
}

const robotsTxt = readFileSync(robotsFile, 'utf8');
const headersTxt = readFileSync(headersFile, 'utf8');
if (!robotsTxt.includes('Allow: /') || !robotsTxt.includes('Sitemap: https://jichangz.homes/sitemap.xml')) {
  throw new Error('Invalid production robots.txt');
}
const firstBlock = headersTxt.split(/\n\s*\n/)[0] || '';
if (firstBlock.startsWith('/*') && /X-Robots-Tag:\s*noindex/i.test(firstBlock)) {
  throw new Error('Production _headers global /* block must not emit X-Robots-Tag: noindex');
}

console.log(
  `PROD CANDIDATE PASS: sitemapUrls=${locs.length}, robots=Allow:/, home=index,follow, search=noindex`
);

// Verify IndexNow dry-run against the isolated candidate sitemap
execSync(`node scripts/indexnow.mjs --dry-run --sitemap .prod-candidate/sitemap.xml`, {
  cwd: root,
  stdio: 'inherit',
});
