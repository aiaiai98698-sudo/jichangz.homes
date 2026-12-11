<script setup lang="ts">
import { computed, ref } from 'vue';
import { freeResources } from '../utils/catalog';

const categoryFilter = ref<string>('all');
const query = ref<string>('');
const categories = computed(() => ['all', ...Array.from(new Set(freeResources.map((r) => r.category)))]);

const filtered = computed(() => {
  const q = query.value.trim().toLowerCase();
  return freeResources.filter((r) => {
    if (categoryFilter.value !== 'all' && r.category !== categoryFilter.value) return false;
    if (!q) return true;
    return (
      r.name.toLowerCase().includes(q) ||
      r.provider.toLowerCase().includes(q) ||
      r.freeType.toLowerCase().includes(q) ||
      r.intro.toLowerCase().includes(q)
    );
  });
});
</script>

<template>
  <section>
    <div class="zf-card" style="margin-bottom:16px;">
      <h2 style="margin:0 0 8px;font-size:20px;">免费资源分享全景库（{{ freeResources.length }} 份 · 8 大分类）</h2>
      <p style="margin:0 0 12px;font-size:13px;color:var(--zf-muted);">
        严格区分开源软件、免费公共服务、免费基础计划与限时额度；不提供盗版、共享付费账号或未经授权安装包，不强行绑定机场购买。
      </p>
      <div style="display:flex;flex-wrap:wrap;gap:10px;margin-bottom:10px;">
        <input
          v-model="query"
          type="search"
          placeholder="搜索资源名、提供方 (Cloudflare/Google/VitePress) 或许可类型..."
          aria-label="搜索免费资源"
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
          {{ cat === 'all' ? `全部 (${freeResources.length})` : cat }}
        </button>
      </div>
    </div>

    <div class="zf-res-grid">
      <article v-for="r in filtered" :key="r.resourceId" :id="r.resourceId" class="zf-card" style="padding:16px;display:flex;flex-direction:column;">
        <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px;">
          <span class="zf-badge zf-badge-primary">{{ r.category }}</span>
          <span class="zf-badge zf-badge-ok">{{ r.freeType }}</span>
        </div>
        <h3 style="margin:0 0 6px;font-size:16.5px;">{{ r.name }}</h3>
        <div style="font-size:12px;color:var(--zf-muted);margin-bottom:6px;">提供方：{{ r.provider }} ｜ 平台：{{ r.platform }}</div>
        <p style="margin:0 0 8px;font-size:13px;line-height:1.6;">{{ r.intro }}</p>
        <p style="margin:0 0 10px;font-size:12.5px;color:var(--zf-warn-text);line-height:1.5;">
          <strong>限制与许可：</strong>{{ r.limitations }}
        </p>
        <div style="margin-top:auto;display:flex;justify-content:space-between;align-items:center;font-size:12px;">
          <a :href="r.officialUrl" target="_blank" rel="noopener noreferrer">官方正版入口 ↗</a>
          <a v-if="r.linkedAiToolId" :href="`/ai/#${r.linkedAiToolId}`">关联 AI 主实体 →</a>
        </div>
      </article>
    </div>
  </section>
</template>

<style scoped>
.zf-res-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}

@media (max-width: 980px) {
  .zf-res-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 600px) {
  .zf-res-grid {
    grid-template-columns: 1fr;
  }
}
</style>
