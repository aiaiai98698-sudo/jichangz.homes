#!/usr/bin/env node
/**
 * Safe IndexNow submission utility for https://jichangz.homes (V6.0 §20).
 * Defaults to --dry-run, deduplicates URLs, supports --diff <u1,u2> and --verify-key,
 * and blocks external HTTP submission unless explicit live authorization & INDEXNOW_KEY are provided.
 * Zero placeholder keys are stored in the repository.
 */

import { existsSync, readFileSync } from 'node:fs';
import { resolve } from 'node:path';

const root = process.cwd();
const isLive = process.argv.includes('--live') && !process.argv.includes('--dry-run');
const verifyKey = process.argv.includes('--verify-key');
const sitemapArgIdx = process.argv.indexOf('--sitemap');
const diffArgIdx = process.argv.indexOf('--diff');

const sitemapPath =
  sitemapArgIdx >= 0 && process.argv[sitemapArgIdx + 1]
    ? resolve(root, process.argv[sitemapArgIdx + 1])
    : resolve(root, 'docs/.vitepress/dist/sitemap.xml');

const host = 'jichangz.homes';
const apiKey = (process.env.INDEXNOW_KEY || '').trim();

if (!existsSync(sitemapPath)) {
  console.log(
    JSON.stringify(
      {
        mode: isLive ? 'live' : 'dry-run',
        status: 'SKIPPED_NO_SITEMAP',
        reason:
          'sitemap.xml not found in default dev dist (indexable: false). Run npm run audit:prod-candidate or pass --sitemap <path> after authorization.',
      },
      null,
      2
    )
  );
  process.exit(0);
}

const xml = readFileSync(sitemapPath, 'utf8');
const sitemapUrls = Array.from(new Set(Array.from(xml.matchAll(/<loc>([^<]+)<\/loc>/g)).map((m) => m[1].trim())));

let queueUrls = sitemapUrls;
if (diffArgIdx >= 0 && process.argv[diffArgIdx + 1]) {
  const requested = process.argv[diffArgIdx + 1]
    .split(',')
    .map((u) => u.trim())
    .filter(Boolean);
  queueUrls = Array.from(new Set(requested.filter((u) => u.startsWith(`https://${host}/`))));
}

let keyStatus = 'UNSET_ENV';
if (apiKey) {
  const keyFileDist = resolve(root, 'docs/.vitepress/dist', `${apiKey}.txt`);
  const keyFileProd = resolve(root, '.prod-candidate', `${apiKey}.txt`);
  const keyFilePub = resolve(root, 'docs/public', `${apiKey}.txt`);
  keyStatus = [keyFileDist, keyFileProd, keyFilePub].some((p) => existsSync(p))
    ? 'KEY_FILE_PRESENT'
    : 'KEY_ENV_SET_BUT_PUBLIC_TXT_MISSING';
}

const payload = {
  host,
  key: apiKey ? `${apiKey.slice(0, 4)}***` : '<REQUIRES_INDEXNOW_KEY_ENV>',
  keyLocation: apiKey ? `https://${host}/${apiKey}.txt` : `https://${host}/<INDEXNOW_KEY>.txt`,
  keyStatus,
  urlCount: queueUrls.length,
  sampleUrls: queueUrls.slice(0, 5),
};

if (verifyKey) {
  console.log('[IndexNow KEY CHECK]', JSON.stringify({ host, keyStatus }, null, 2));
}

if (!isLive) {
  console.log('[IndexNow DRY-RUN] External HTTP submission disabled.');
  console.log(JSON.stringify(payload, null, 2));
  process.exit(0);
}

if (!apiKey) {
  console.error('ERROR: INDEXNOW_KEY environment variable is required for --live mode.');
  process.exit(1);
}

console.error('Blocked: live external IndexNow submission requires explicit production deployment authorization.');
process.exit(1);
