<script setup lang="ts">
import { computed, ref } from 'vue';
import { aiTools } from '../utils/catalog';

const categoryFilter = ref<string>('all');
const query = ref<string>('');
const categories = computed(() => ['all', ...Array.from(new Set(aiTools.map((t) => t.category)))]);

const filtered = computed(() => {
  const q = query.value.trim().toLowerCase();
  return aiTools.filter((t) => {
    if (categoryFilter.value !== 'all' && t.category !== categoryFilter.value) return false;
    if (!q) return true;
    return (
      t.name.toLowerCase().includes(q) ||
      t.provider.toLowerCase().includes(q) ||
      t.intro.toLowerCase().includes(q)
    );
  });
});
</script>

<template>
  <section>
    <div class="zf-card" style="margin-bottom:16px;">
      <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-bottom:12px;">
        <h2 style="margin:0;font-size:20px;">通用 AI 工具全景档案库（{{ aiTools.length }} 款 · 8 大分类）</h2>
        <a href="/ai/short-drama/" class="zf-btn zf-btn-accent">进入 AI 短剧与漫剧制作专题 →</a>
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:10px;margin-bottom:10px;">
        <input
          v-model="query"
          type="search"
          placeholder="搜索工具名称、提供方 (OpenAI/Anthropic/Google) 或功能..."
          aria-label="搜索 AI 工具"
          style="flex:1;min-width:220px;padding:8px 12px;border:1px solid var(--zf-border);border-radius:8px;font-size:13.5px;"
        />
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:6px;">
        <button
          v-for="cat in categories"
          :key="cat"
          type="button"
          class="zf-btn"
          :class="{ 'zf-btn-primary': categoryFilter === cat }"
          @click="categoryFilter = cat"
        >
          {{ cat === 'all' ? `全部 (${aiTools.length})` : cat }}
        </button>
      </div>
    </div>

    <div class="zf-ai-grid">
      <article v-for="t in filtered" :key="t.toolId" :id="t.toolId" class="zf-card" style="padding:16px;display:flex;flex-direction:column;">
        <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px;">
          <span class="zf-badge zf-badge-primary">{{ t.category }}</span>
          <span class="zf-badge zf-badge-unknown">{{ t.provider }}</span>
          <span v-if="t.isHistorical" class="zf-badge zf-badge-warn">历史档案</span>
        </div>
        <h3 style="margin:0 0 6px;font-size:16.5px;">{{ t.name }}</h3>
        <p style="margin:0 0 8px;font-size:13px;color:var(--zf-ink);line-height:1.6;">{{ t.intro }}</p>
        <p style="margin:0 0 10px;font-size:12.5px;color:var(--zf-warn-text);line-height:1.5;">
          <strong>使用条件与限制：</strong>{{ t.limitations }}
        </p>
        <div style="margin-top:auto;display:flex;justify-content:space-between;align-items:center;font-size:12px;">
          <a :href="t.officialUrl" target="_blank" rel="noopener noreferrer">官方入口 ↗</a>
          <span style="color:var(--zf-muted);">{{ t.code }} · 未独立实测</span>
        </div>
      </article>
    </div>
  </section>
</template>

<style scoped>
.zf-ai-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}

@media (max-width: 980px) {
  .zf-ai-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 600px) {
  .zf-ai-grid {
    grid-template-columns: 1fr;
  }
}
</style>
