<script setup lang="ts">
import { computed, ref } from 'vue';
import { brands, getPlansForBrand, getEvidenceForBrand } from '../utils/catalog';

const query = ref('');
const tierFilter = ref<'all' | 'recommended' | 'other' | 'historical' | 'with-evidence'>('all');

const filtered = computed(() => {
  const q = query.value.trim().toLowerCase();
  return brands.filter((b) => {
    if (tierFilter.value === 'recommended' && !b.isCommercialRecommended) return false;
    if (tierFilter.value === 'other' && b.isCommercialRecommended) return false;
    if (tierFilter.value === 'historical' && !b.isHistorical) return false;
    if (tierFilter.value === 'with-evidence' && getEvidenceForBrand(b.brandId).length === 0) return false;
    if (!q) return true;
    return (
      b.name.toLowerCase().includes(q) ||
      b.brandId.toLowerCase().includes(q) ||
      b.researchFocus.toLowerCase().includes(q) ||
      b.protocols.join(' ').toLowerCase().includes(q) ||
      b.routes.join(' ').toLowerCase().includes(q)
    );
  });
});
</script>

<template>
  <section aria-labelledby="zatlas-heading">
    <div class="zf-card" style="margin-bottom:16px;">
      <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:12px;margin-bottom:12px;">
        <div>
          <span class="zf-badge zf-badge-primary">Z-Atlas · 全品牌研究档案（34 家）</span>
          <h2 id="zatlas-heading" style="margin:8px 0 4px;font-size:20px;">搜索与筛选 34 家机场品牌档案</h2>
        </div>
        <span style="font-size:13px;color:var(--zf-muted);">
          商业展示序 ≠ 性能排名；历史档案（4家）明确隔离标注
        </span>
      </div>

      <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;">
        <input
          v-model="query"
          type="search"
          placeholder="搜索品牌名、协议 (VLESS/Trojan)、线路 (IEPL/BGP) 或关键词..."
          aria-label="搜索机场品牌"
          style="flex:1;min-width:220px;padding:9px 12px;border:1px solid var(--zf-border);border-radius:8px;font-size:14px;"
        />
        <div style="display:flex;flex-wrap:wrap;gap:6px;">
          <button type="button" class="zf-btn" :class="{ 'zf-btn-primary': tierFilter === 'all' }" @click="tierFilter = 'all'">
            全部 (34)
          </button>
          <button type="button" class="zf-btn" :class="{ 'zf-btn-primary': tierFilter === 'recommended' }" @click="tierFilter = 'recommended'">
            商业精选 (15)
          </button>
          <button type="button" class="zf-btn" :class="{ 'zf-btn-primary': tierFilter === 'other' }" @click="tierFilter = 'other'">
            其他收录 (19)
          </button>
          <button type="button" class="zf-btn" :class="{ 'zf-btn-primary': tierFilter === 'with-evidence' }" @click="tierFilter = 'with-evidence'">
            含实测截图
          </button>
          <button type="button" class="zf-btn" :class="{ 'zf-btn-primary': tierFilter === 'historical' }" @click="tierFilter = 'historical'">
            历史档案 (4)
          </button>
        </div>
      </div>
    </div>

    <div v-if="filtered.length === 0" class="zf-card" style="text-align:center;">
      <p style="margin:0 0 10px;">未找到符合条件的品牌记录。</p>
      <button type="button" class="zf-btn zf-btn-primary" @click="query = ''; tierFilter = 'all'">重置检索</button>
    </div>

    <div class="zf-atlas-grid">
      <article v-for="b in filtered" :key="b.brandId" class="zf-card" style="padding:16px;display:flex;flex-direction:column;">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;">
          <span class="zf-badge" :class="b.isPrimary ? 'zf-badge-gold' : b.isCommercialRecommended ? 'zf-badge-primary' : 'zf-badge-unknown'">
            #{{ String(b.displayOrder).padStart(2, '0') }} · {{ b.tier }}
          </span>
          <span v-if="b.isHistorical" class="zf-badge zf-badge-warn">历史档案</span>
          <span v-else-if="getEvidenceForBrand(b.brandId).length" class="zf-badge zf-badge-ok">含截图</span>
        </div>

        <h3 style="margin:0 0 6px;font-size:17px;">
          <a :href="b.canonicalUrl" style="color:var(--zf-ink);text-decoration:none;">{{ b.name }}</a>
        </h3>
        <div style="font-size:12.5px;color:var(--zf-primary);font-weight:600;margin-bottom:6px;" class="tabular-nums">
          {{ getPlansForBrand(b.brandId).length }} 档套餐记录 · {{ b.routes.concat(b.protocols).join(' / ') || '技术协议待核' }}
        </div>
        <p style="margin:0 0 12px;font-size:13px;color:var(--zf-muted);line-height:1.55;">
          {{ b.researchFocus }}
        </p>

        <div style="margin-top:auto;display:flex;justify-content:space-between;align-items:center;">
          <a :href="b.canonicalUrl" class="zf-btn" style="padding:6px 10px;font-size:12.5px;">阅读评测与档案 →</a>
          <span style="font-size:11.5px;color:var(--zf-muted);">{{ b.dataStatus }}</span>
        </div>
      </article>
    </div>
  </section>
</template>

<style scoped>
.zf-atlas-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}

@media (max-width: 980px) {
  .zf-atlas-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 600px) {
  .zf-atlas-grid {
    grid-template-columns: 1fr;
  }
}
</style>
