<script setup lang="ts">
import { brands, getPlansForBrand, getAffiliateForBrand, getEvidenceForBrand } from '../utils/catalog';

const recommended = brands.filter((b) => b.isCommercialRecommended);

function getEntryHint(brandId: string) {
  const bPlans = getPlansForBrand(brandId);
  if (!bPlans.length) return '暂无套餐记录';
  const monthly = bPlans.find((p) => p.billingCycle === 'monthly' && p.price !== null);
  const yearly = bPlans.find((p) => p.billingCycle === 'yearly' && p.price !== null);
  const parts: string[] = [];
  if (monthly) parts.push(`月付 ¥${monthly.price}${monthly.trafficGB ? ` / ${monthly.trafficGB}GB` : ''}`);
  if (yearly) parts.push(`年付 ¥${yearly.price}${yearly.trafficGB ? ` / ${yearly.trafficGB}GB月` : ''}`);
  if (!parts.length && bPlans[0].price !== null) {
    parts.push(`${bPlans[0].name} ¥${bPlans[0].price}`);
  }
  return parts.join(' · ');
}
</script>

<template>
  <section aria-labelledby="commercial-brands-heading">
    <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-end;gap:12px;margin-bottom:14px;">
      <div>
        <h2 id="commercial-brands-heading" style="margin:0;font-size:22px;color:var(--zf-ink);">
          15 家商业精选品牌（固定顺序 · 非性能排名）
        </h2>
        <p style="margin:4px 0 0;font-size:13.5px;color:var(--zf-muted);">
          展示顺序按项目指定商业清单固定排列（光速云第一主推），不代表速度、延迟或稳定性排序；点击任意品牌查看完整价格、局限与证据状态。
        </p>
      </div>
      <a href="/brands/" class="zf-btn">查看全部 34 家品牌档案 →</a>
    </div>

    <div class="zf-brand-grid">
      <article v-for="brand in recommended" :key="brand.brandId" class="zf-card zf-brand-card">
        <div style="display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;">
          <span class="zf-badge" :class="brand.isPrimary ? 'zf-badge-gold' : 'zf-badge-primary'">
            #{{ String(brand.displayOrder).padStart(2, '0') }} · {{ brand.isPrimary ? '第一主推' : '商业推荐' }}
          </span>
          <span v-if="getEvidenceForBrand(brand.brandId).length" class="zf-badge zf-badge-ok">含测速截图</span>
          <span v-else class="zf-badge zf-badge-unknown">仅品牌/文字资料</span>
        </div>

        <h3 style="margin:0 0 6px;font-size:17px;">
          <a :href="brand.canonicalUrl" style="color:var(--zf-ink);text-decoration:none;">{{ brand.name }}</a>
        </h3>
        <p style="margin:0 0 8px;font-size:13px;color:var(--zf-primary);font-weight:600;" class="tabular-nums">
          {{ getEntryHint(brand.brandId) }}
        </p>
        <p style="margin:0 0 12px;font-size:13px;color:var(--zf-muted);line-height:1.55;">
          {{ brand.researchFocus }}
        </p>

        <div style="display:flex;flex-wrap:wrap;gap:6px;margin-top:auto;">
          <a :href="brand.canonicalUrl" class="zf-btn" style="padding:6px 10px;font-size:12.5px;">品牌档案</a>
          <a
            v-if="getAffiliateForBrand(brand.brandId)?.url && !brand.isHistorical"
            :href="getAffiliateForBrand(brand.brandId)?.url!"
            target="_blank"
            rel="nofollow sponsored noopener"
            class="zf-btn zf-btn-primary"
            style="padding:6px 10px;font-size:12.5px;"
          >
            官网注册
          </a>
        </div>
      </article>
    </div>
    <p style="margin:10px 0 0;font-size:12.5px;color:var(--zf-muted);">
      商业披露：以上品牌链接含推广链接，通过链接注册可能为本站带来佣金；客观数据对比请使用 <a href="/compare/">Z-Compare 横向比较</a>。
    </p>
  </section>
</template>

<style scoped>
.zf-brand-grid {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 14px;
}

@media (max-width: 1024px) {
  .zf-brand-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}

@media (max-width: 640px) {
  .zf-brand-grid {
    grid-template-columns: 1fr;
  }
}

.zf-brand-card {
  display: flex;
  flex-direction: column;
  padding: 16px;
}
</style>
