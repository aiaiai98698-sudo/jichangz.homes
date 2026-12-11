<script setup lang="ts">
import { GUANGSUYUN_FIXED_4_PLANS, getAffiliateForBrand } from '../utils/catalog';

const aff = getAffiliateForBrand('guangsuyun');
</script>

<template>
  <section class="zf-card" aria-labelledby="gsy-fixed-heading">
    <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-start;gap:12px;margin-bottom:16px;">
      <div>
        <div style="display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:8px;">
          <span class="zf-badge zf-badge-gold">第一商业主推 · 固定四档展示</span>
          <span class="zf-badge zf-badge-primary">2020年资料记载</span>
          <span class="zf-badge zf-badge-warn">优惠码 AMM（适用范围待核）</span>
        </div>
        <h2 id="gsy-fixed-heading" style="margin:0;font-size:22px;color:var(--zf-ink);">
          光速云旗舰品牌：固定四档代表套餐（月付 → 年付 → 一次性）
        </h2>
        <p style="margin:6px 0 0;font-size:13.5px;color:var(--zf-muted);">
          本区块按固定档位与顺序静态展示，不因筛选器或个人画像自动替换或智能化排序。其余三档（34元/680元等）见<a href="/brands/guangsuyun/">光速云完整七档深评</a>。
        </p>
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:8px;">
        <a href="/brands/guangsuyun/" class="zf-btn">查看万字旗舰深评</a>
        <a
          v-if="aff?.url"
          :href="aff.url"
          target="_blank"
          rel="nofollow sponsored noopener"
          class="zf-btn zf-btn-primary"
        >
          前往光速云注册
        </a>
      </div>
    </div>

    <div class="zf-fixed-grid">
      <article v-for="plan in GUANGSUYUN_FIXED_4_PLANS" :key="plan.planId" class="zf-plan-tile">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">
          <span class="zf-badge zf-badge-primary">{{ plan.cycleLabel }}</span>
          <span style="font-size:12px;color:var(--zf-muted);">固定展示档</span>
        </div>
        <h3 style="margin:10px 0 6px;font-size:16px;color:var(--zf-ink);">{{ plan.name }}</h3>
        <div class="tabular-nums" style="font-size:22px;font-weight:800;color:var(--zf-primary);">{{ plan.priceDisplay }}</div>
        <div class="tabular-nums" style="font-size:14px;font-weight:600;color:var(--zf-ink);margin-top:4px;">{{ plan.trafficDisplay }}</div>
        <p style="margin:8px 0 0;font-size:12.5px;color:var(--zf-muted);line-height:1.55;">{{ plan.note }}</p>
      </article>
    </div>

    <p style="margin:14px 0 0;font-size:12.5px;color:var(--zf-muted);">
      商业披露：含推广链接，通过链接注册可能为本站带来佣金。以上为原始资料价格记录，不冒充实时在售报价。
    </p>
  </section>
</template>

<style scoped>
.zf-fixed-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 14px;
}

@media (max-width: 980px) {
  .zf-fixed-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 560px) {
  .zf-fixed-grid {
    grid-template-columns: 1fr;
  }
}

.zf-plan-tile {
  background: var(--zf-bg);
  border: 1px solid var(--zf-border);
  border-radius: 12px;
  padding: 16px;
}
</style>
