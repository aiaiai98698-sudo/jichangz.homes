<script setup lang="ts">
import { computed, ref } from 'vue';
import { evidenceRecords, dataConflicts } from '../utils/catalog';

const filterType = ref<'all' | 'confirmed' | 'unsigned'>('all');
const activeItem = ref<(typeof evidenceRecords)[number] | null>(null);

const filteredEvidence = computed(() => {
  if (filterType.value === 'confirmed') return evidenceRecords.filter((e) => e.attributionConfirmed);
  if (filterType.value === 'unsigned') return evidenceRecords.filter((e) => !e.attributionConfirmed);
  return evidenceRecords;
});
</script>

<template>
  <section aria-labelledby="zevid-heading">
    <div class="zf-card" style="margin-bottom:18px;">
      <span class="zf-badge zf-badge-primary">Z-Evidence · 第三独立工程</span>
      <h2 id="zevid-heading" style="margin:8px 0 6px;font-size:21px;">
        全站实测截图、原始来源与数据冲突归档（{{ evidenceRecords.length }} 张截图 · {{ dataConflicts.length }} 项冲突）
      </h2>
      <p style="margin:0 0 12px;font-size:13.5px;color:var(--zf-muted);line-height:1.65;">
        所有原始图片均保留原生像素与测试时间水印；<code>review-required</code> 代表已归档用户提供测试图但尚未完成外部二次复核；图面未含品牌名称的 MiaoKo 截图单独标注为 <code>图面未含品牌标识/待核归属</code>。
      </p>
      <div style="display:flex;flex-wrap:wrap;gap:8px;">
        <button type="button" class="zf-btn" :class="{ 'zf-btn-primary': filterType === 'all' }" @click="filterType = 'all'">
          全部证据 ({{ evidenceRecords.length }})
        </button>
        <button type="button" class="zf-btn" :class="{ 'zf-btn-primary': filterType === 'confirmed' }" @click="filterType = 'confirmed'">
          已对应品牌测速图 ({{ evidenceRecords.filter((e) => e.attributionConfirmed).length }})
        </button>
        <button type="button" class="zf-btn" :class="{ 'zf-btn-primary': filterType === 'unsigned' }" @click="filterType = 'unsigned'">
          图面未含品牌标识 / 待核归属 ({{ evidenceRecords.filter((e) => !e.attributionConfirmed).length }})
        </button>
      </div>
    </div>

    <div class="zf-evid-grid">
      <article v-for="item in filteredEvidence" :key="item.evidenceId" class="zf-card" style="padding:14px;">
        <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px;">
          <span class="zf-badge" :class="item.attributionConfirmed ? 'zf-badge-ok' : 'zf-badge-warn'">
            {{ item.attributionConfirmed ? `measured · ${item.reviewStatus}` : '图面未含品牌标识 / 待核归属' }}
          </span>
          <span class="zf-badge zf-badge-unknown">{{ item.protocolDisplayed }}</span>
        </div>

        <h3 style="margin:0 0 6px;font-size:15px;color:var(--zf-ink);">{{ item.title }}</h3>
        <div style="font-size:12px;color:var(--zf-muted);margin-bottom:8px;">
          测试时间：{{ item.observedAt }} ｜ 工具：{{ item.toolFamily }}
        </div>

        <a
          :href="item.file"
          target="_blank"
          rel="noopener noreferrer"
          style="display:block;border:1px solid var(--zf-border);border-radius:8px;overflow:hidden;background:#F8FAFC;"
          @click.prevent="activeItem = item"
        >
          <img
            :src="item.previewFile || item.file"
            :alt="item.altText"
            loading="lazy"
            width="560"
            height="700"
            style="width:100%;height:240px;object-fit:cover;object-position:top;display:block;"
          />
        </a>

        <p style="margin:8px 0 6px;font-size:12.5px;color:var(--zf-muted);line-height:1.55;">
          {{ item.caption }}
        </p>
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-top:8px;">
          <button type="button" class="zf-btn" style="padding:5px 10px;font-size:12px;" @click="activeItem = item">
            放大查看原图与局限
          </button>
          <a :href="`/brands/${item.brandId}/`" style="font-size:12.5px;font-weight:600;color:var(--zf-primary);">
            关联品牌页 →
          </a>
        </div>
      </article>
    </div>

    <div v-if="activeItem" class="zf-modal-backdrop" role="dialog" aria-modal="true" @click.self="activeItem = null">
      <div class="zf-modal-box">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:10px;margin-bottom:10px;">
          <strong>{{ activeItem.title }}</strong>
          <button type="button" class="zf-btn" @click="activeItem = null">关闭</button>
        </div>
        <img :src="activeItem.file" :alt="activeItem.altText" style="max-width:100%;height:auto;border:1px solid var(--zf-border);border-radius:8px;" />
        <ul style="margin:10px 0 0;padding-left:18px;font-size:13px;color:var(--zf-muted);">
          <li v-for="(lim, i) in activeItem.limitations" :key="i">{{ lim }}</li>
        </ul>
      </div>
    </div>

    <div class="zf-card" style="margin-top:24px;">
      <h3 style="margin:0 0 12px;font-size:18px;">已登记数据冲突与处理口径（{{ dataConflicts.length }} 项）</h3>
      <div class="zf-table-wrap">
        <table class="zf-table">
          <thead>
            <tr>
              <th>冲突编号</th>
              <th>涉及对象</th>
              <th>冲突描述</th>
              <th>本站处理原则</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="c in dataConflicts" :key="c.conflictId">
              <td><code>{{ c.conflictId }}</code></td>
              <td>{{ c.brandId }}</td>
              <td style="font-size:13px;">{{ c.summary }}</td>
              <td style="font-size:13px;color:var(--zf-primary);">{{ c.resolution }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </section>
</template>

<style scoped>
.zf-evid-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}

@media (max-width: 980px) {
  .zf-evid-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 600px) {
  .zf-evid-grid {
    grid-template-columns: 1fr;
  }
}

.zf-modal-backdrop {
  position: fixed;
  inset: 0;
  background: rgba(16, 24, 39, 0.72);
  z-index: 90;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 20px;
}

.zf-modal-box {
  background: var(--zf-surface);
  border-radius: 14px;
  padding: 18px;
  max-width: 920px;
  max-height: 90vh;
  overflow-y: auto;
  width: 100%;
}
</style>
