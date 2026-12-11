<script setup lang="ts">
import { computed, onMounted, ref } from 'vue';
import { brands, clients, aiTools, freeResources, shortDramaTools, networkEntities } from '../utils/catalog';

interface SearchResult {
  title: string;
  url: string;
  excerpt: string;
  category: string;
}

const query = ref<string>('');
const activeCategory = ref<string>('all');
const results = ref<SearchResult[]>([]);
const engineMode = ref<'pagefind' | 'local-fallback'>('local-fallback');
const searching = ref<boolean>(false);
let pfInstance: any = null;

const categories = [
  { id: 'all', label: '全部分类' },
  { id: 'brand', label: '机场品牌' },
  { id: 'client', label: '客户端' },
  { id: 'network', label: '网络技术' },
  { id: 'ai', label: 'AI 工具' },
  { id: 'short-drama', label: 'AI 短剧' },
  { id: 'resource', label: '免费资源' },
];

const quickTags = [
  '光速云',
  'Roxi',
  '99元年付',
  '147元一次性',
  'Clash',
  'Shadowrocket',
  '小火箭',
  '圈X',
  '软路由',
  'IEPL',
  '节点超时',
  'ChatGPT',
  'AI短剧',
  'AI漫剧',
  'Seedance',
  'AI角色一致性',
  'AI短剧成本',
  '免费SEO工具',
];

const fallbackIndex = computed<SearchResult[]>(() => {
  const list: SearchResult[] = [];
  brands.forEach((b) =>
    list.push({
      title: `${b.name} 品牌评测与套餐档案`,
      url: b.canonicalUrl,
      excerpt: `${b.researchFocus} · ${b.summary.slice(0, 90)}`,
      category: 'brand',
    })
  );
  clients.forEach((c) =>
    list.push({
      title: `${c.name} 客户端（${c.platforms.join(' / ')}）`,
      url: c.canonicalUrl,
      excerpt: `${c.researchFocus} · ${c.facts}`,
      category: 'client',
    })
  );
  networkEntities.forEach((n) =>
    list.push({
      title: `${n.name}（${n.category}）`,
      url: n.id === 'iepl' || n.id === 'iplc' ? '/network/iepl-iplc/' : `/network/#${n.id}`,
      excerpt: n.summary,
      category: 'network',
    })
  );
  aiTools.forEach((a) =>
    list.push({
      title: `${a.name} · ${a.category}`,
      url: a.canonicalUrl,
      excerpt: a.intro,
      category: 'ai',
    })
  );
  shortDramaTools.forEach((s) =>
    list.push({
      title: `${s.name} · AI短剧（${s.category}）`,
      url: s.canonicalUrl,
      excerpt: s.shortDramaRole,
      category: 'short-drama',
    })
  );
  freeResources.forEach((r) =>
    list.push({
      title: `${r.name} · ${r.freeType}`,
      url: r.canonicalUrl,
      excerpt: r.intro,
      category: 'resource',
    })
  );
  list.push(
    { title: '机场节点超时排查指南', url: '/diagnostics/', excerpt: '节点全部超时、系统时间与订阅更新诊断步骤', category: 'network' },
    { title: 'AI短剧与AI漫剧制作全流程与角色一致性', url: '/ai/short-drama/', excerpt: '九步制作流程、角色卡、分镜表与版权规范', category: 'short-drama' },
    { title: 'AI短剧制作成本与预算计算器', url: '/ai/short-drama/cost/', excerpt: '按秒、积分、次数及返工系数预算单集成本', category: 'short-drama' },
    { title: '光速云 99元年付 与 147元一次性套餐详解', url: '/brands/guangsuyun/', excerpt: '轻量版99元/年69GB/月，斯诺克147元/次247GB总量', category: 'brand' }
  );
  return list;
});

onMounted(async () => {
  try {
    const pfUrl = '/pagefind/pagefind.js';
    const mod = await import(/* @vite-ignore */ pfUrl);
    if (mod && typeof mod.search === 'function') {
      pfInstance = mod;
      await pfInstance.init?.();
      engineMode.value = 'pagefind';
    }
  } catch {
    engineMode.value = 'local-fallback';
  }
});

function inferCategory(url: string): string {
  if (url.includes('/brands/') || url.includes('/recommend/') || url.includes('/pricing/')) return 'brand';
  if (url.includes('/clients/') || url.includes('/compatibility/')) return 'client';
  if (url.includes('/short-drama/')) return 'short-drama';
  if (url.includes('/ai/')) return 'ai';
  if (url.includes('/resources/')) return 'resource';
  return 'network';
}

async function runSearch(term?: string) {
  if (term !== undefined) query.value = term;
  const q = query.value.trim();
  if (!q) {
    results.value = [];
    return;
  }
  searching.value = true;
  try {
    if (pfInstance) {
      const searchOpts =
        activeCategory.value === 'all'
          ? {}
          : { filters: { category: activeCategory.value } };
      const res = await pfInstance.search(q, searchOpts);
      const loaded = await Promise.all(
        res.results.slice(0, 24).map(async (item: any) => {
          const d = await item.data();
          return {
            title: d.meta?.title || d.url,
            url: d.url,
            excerpt: d.excerpt || '',
            category: activeCategory.value === 'all' ? inferCategory(d.url || '') : activeCategory.value,
          } as SearchResult;
        })
      );
      if (loaded.length > 0) {
        results.value = loaded;
        return;
      }
    }
    const ql = q.toLowerCase();
    results.value = fallbackIndex.value.filter(
      (item) =>
        item.title.toLowerCase().includes(ql) ||
        item.excerpt.toLowerCase().includes(ql) ||
        item.url.toLowerCase().includes(ql)
    );
  } finally {
    searching.value = false;
  }
}

const visibleResults = computed(() => {
  if (activeCategory.value === 'all') return results.value;
  return results.value.filter((r) => r.category === activeCategory.value);
});

function clearSearch() {
  query.value = '';
  results.value = [];
}
</script>

<template>
  <section class="zf-card" aria-labelledby="pf-search-heading">
    <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:8px;margin-bottom:10px;">
      <span class="zf-badge zf-badge-primary">
        全文检索引擎：{{ engineMode === 'pagefind' ? 'Pagefind 中文静态索引已就绪' : '本地结构化索引模式（构建后启用 Pagefind）' }}
      </span>
      <span style="font-size:12px;color:var(--zf-muted);">不采集隐私搜索历史 · 不冒充实时外网 AI 搜索</span>
    </div>

    <h2 id="pf-search-heading" style="margin:4px 0 12px;font-size:21px;">全站内容、品牌、工具与问答检索</h2>

    <form style="display:flex;gap:8px;margin-bottom:12px;" @submit.prevent="runSearch()">
      <input
        v-model="query"
        type="search"
        placeholder="输入品牌、套餐、客户端、技术术语、AI短剧或故障词..."
        aria-label="站内全文搜索"
        style="flex:1;padding:10px 14px;border:1px solid var(--zf-border-strong);border-radius:10px;font-size:15px;"
        @input="runSearch()"
      />
      <button type="submit" class="zf-btn zf-btn-primary">搜索</button>
      <button v-if="query" type="button" class="zf-btn" @click="clearSearch">清空</button>
    </form>

    <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:14px;">
      <span style="font-size:12px;color:var(--zf-muted);align-self:center;">常用测试检索词：</span>
      <button
        v-for="tag in quickTags"
        :key="tag"
        type="button"
        class="zf-btn"
        style="padding:4px 9px;font-size:12px;"
        @click="runSearch(tag)"
      >
        {{ tag }}
      </button>
    </div>

    <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:16px;">
      <button
        v-for="cat in categories"
        :key="cat.id"
        type="button"
        class="zf-btn"
        :class="{ 'zf-btn-primary': activeCategory === cat.id }"
        style="padding:5px 10px;font-size:12.5px;"
        @click="activeCategory = cat.id; runSearch()"
      >
        {{ cat.label }}
      </button>
    </div>

    <div v-if="!query" style="padding:20px;text-align:center;color:var(--zf-muted);border:1px dashed var(--zf-border);border-radius:10px;">
      请输入关键词或点击上方检索词（如“光速云”、“99元年付”、“Clash”、“AI短剧成本”）开始全站检索。
    </div>

    <div v-else-if="!searching && visibleResults.length === 0" style="padding:20px;text-align:center;border:1px dashed var(--zf-border);border-radius:10px;">
      <strong>未找到与“{{ query }}”匹配的公开文档。</strong>
      <p style="margin:6px 0 12px;font-size:13px;color:var(--zf-muted);">您可以尝试切换“全部分类”、更换别名或前往 Z-Finder 条件筛选。</p>
      <button type="button" class="zf-btn" @click="activeCategory = 'all'; clearSearch()">重置检索</button>
    </div>

    <div v-else style="display:flex;flex-direction:column;gap:10px;">
      <div style="font-size:12.5px;color:var(--zf-muted);">共匹配 {{ visibleResults.length }} 条公开页面与实体记录：</div>
      <article v-for="(item, idx) in visibleResults" :key="`${item.url}-${idx}`" class="zf-card" style="padding:14px;">
        <h3 style="margin:0 0 6px;font-size:16px;">
          <a :href="item.url" style="color:var(--zf-primary);">{{ item.title }}</a>
        </h3>
        <div style="font-size:12px;color:var(--zf-muted);margin-bottom:4px;">{{ item.url }}</div>
        <p style="margin:0;font-size:13px;line-height:1.6;" v-html="item.excerpt" />
      </article>
    </div>
  </section>
</template>
