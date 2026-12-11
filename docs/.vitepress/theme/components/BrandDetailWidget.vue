<script setup lang="ts">
import { computed } from 'vue';
import {
  getBrandBySlug,
  getPlansForBrand,
  getEvidenceForBrand,
  getAffiliateForBrand,
  getQuestionsForEntity,
  dataConflicts,
  BILLING_CYCLE_LABELS,
  RESET_PERIOD_LABELS,
} from '../utils/catalog';
import ObservatoryReport from './ObservatoryReport.vue';

const props = defineProps<{
  brandId: string;
}>();

const brand = computed(() => getBrandBySlug(props.brandId)!);
const brandPlans = computed(() => getPlansForBrand(props.brandId));
const brandEvidence = computed(() => getEvidenceForBrand(props.brandId));
const affiliate = computed(() => getAffiliateForBrand(props.brandId));
const brandQAs = computed(() => getQuestionsForEntity(props.brandId));
const brandConflicts = computed(() =>
  dataConflicts.filter((c) => c.brandId.split(',').includes(props.brandId))
);
</script>

<template>
  <div class="zf-brand-widget">
    <div class="zf-card" style="margin-bottom:20px;background:var(--zf-mist);">
      <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-bottom:10px;">
        <div style="display:flex;flex-wrap:wrap;gap:6px;">
          <span class="zf-badge" :class="brand.isPrimary ? 'zf-badge-gold' : 'zf-badge-primary'">
            展示序 #{{ String(brand.displayOrder).padStart(2, '0') }} · {{ brand.tier }}
          </span>
          <span class="zf-badge" :class="brand.isHistorical ? 'zf-badge-warn' : 'zf-badge-unknown'">
            {{ brand.isHistorical ? '历史档案（现行在售未确认）' : 'user_supplied · 在售待核验' }}
          </span>
          <span v-if="brandEvidence.length" class="zf-badge zf-badge-ok">
            含 {{ brandEvidence.length }} 张原始截图证据
          </span>
        </div>
        <span style="font-size:12px;color:var(--zf-muted);">资料来源：V2.2（行 {{ brand.sourceLines }}）</span>
      </div>

      <p style="margin:0;font-size:14.5px;line-height:1.7;color:var(--zf-ink);">
        <strong>Answer-First 结论：</strong>{{ brand.summary }}
      </p>

      <div
        v-if="!brand.isHistorical && affiliate?.url"
        style="display:flex;flex-wrap:wrap;align-items:center;gap:12px;margin-top:14px;padding-top:12px;border-top:1px solid var(--zf-border);"
      >
        <a
          :href="affiliate.url"
          target="_blank"
          rel="nofollow sponsored noopener"
          class="zf-btn zf-btn-primary"
        >
          前往 {{ brand.name }} 官方注册入口
        </a>
        <span v-if="brand.couponCode" class="zf-badge zf-badge-gold">
          记载优惠码/邀请码：{{ brand.couponCode }}（适用范围与有效性需实测确认）
        </span>
        <span style="font-size:12px;color:var(--zf-muted);">{{ affiliate.disclosure }}</span>
      </div>

      <div
        v-else
        style="margin-top:12px;padding:10px 12px;border-radius:8px;background:var(--zf-warn-bg);color:var(--zf-warn-text);font-size:13px;"
      >
        当前品牌属于历史档案或现行运营状态未确认，本页不激活商业注册 CTA 按钮，仅保留原始资料供研究核对。
      </div>
    </div>

    <h2 id="pricing">{{ brand.name }} 套餐价格结构（{{ brandPlans.length }} 档记录）</h2>
    <p style="font-size:13.5px;color:var(--zf-muted);">
      {{ brand.name }}（#{{ String(brand.displayOrder).padStart(2, '0') }}）实付总额与折合月价分列展示；缺失流量或重置字段保持原貌。
    </p>
    <div class="zf-table-wrap" style="margin-bottom:20px;">
      <table class="zf-table">
        <thead>
          <tr>
            <th>套餐名称</th>
            <th>付款周期</th>
            <th>实际付款</th>
            <th>折合月价</th>
            <th>名义流量</th>
            <th>重置口径</th>
            <th>名义每GB</th>
            <th>状态/行号</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="p in brandPlans" :key="p.planId">
            <td><strong>{{ p.name }}</strong></td>
            <td>{{ BILLING_CYCLE_LABELS[p.billingCycle] || p.billingCycle }}</td>
            <td class="tabular-nums"><strong>{{ p.price !== null ? `¥${p.price}` : p.priceRaw }}</strong></td>
            <td class="tabular-nums">{{ p.monthlyEquivalent !== null ? `¥${p.monthlyEquivalent}/月` : '不适用' }}</td>
            <td class="tabular-nums">{{ p.trafficGB !== null ? `${p.trafficGB} GB` : '未知/缺失' }}</td>
            <td>{{ RESET_PERIOD_LABELS[p.trafficResetPeriod] || p.resetRaw || '未知' }}</td>
            <td class="tabular-nums">{{ p.nominalCostPerGB !== null ? `¥${p.nominalCostPerGB}` : '未知' }}</td>
            <td style="font-size:12px;color:var(--zf-muted);">{{ p.saleStatus }} · #{{ p.sourceLine }}</td>
          </tr>
        </tbody>
      </table>
    </div>

    <ObservatoryReport :brand-id="brand.brandId" mode="brand-observatory" style="margin-bottom:20px;" />

    <div v-if="brandEvidence.length" id="evidence" style="margin-bottom:22px;">
      <h2>实测截图与证据状态（{{ brandEvidence.length }} 份）</h2>
      <div v-for="ev in brandEvidence" :key="ev.evidenceId" class="zf-card" style="margin-bottom:14px;">
        <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px;">
          <span class="zf-badge" :class="ev.attributionConfirmed ? 'zf-badge-ok' : 'zf-badge-warn'">
            {{ ev.attributionConfirmed ? `${ev.dataStatus} · ${ev.reviewStatus}` : '图面未含品牌标识 / 待核归属' }}
          </span>
          <span class="zf-badge zf-badge-unknown">协议：{{ ev.protocolDisplayed }}</span>
          <span class="zf-badge zf-badge-unknown">日期：{{ ev.observedAt }}</span>
        </div>
        <h3 style="margin:0 0 8px;font-size:16px;">{{ ev.title }}</h3>
        <img
          :src="ev.previewFile || ev.file"
          :alt="ev.altText"
          loading="lazy"
          width="560"
          height="700"
          style="max-width:560px;width:100%;height:auto;border:1px solid var(--zf-border);border-radius:8px;"
        />
        <div style="margin-top:6px;font-size:12px;">
          <a :href="ev.file" target="_blank" rel="noopener noreferrer">查看未压缩原始测试图 ↗</a>
        </div>
        <p style="margin:8px 0 4px;font-size:13px;color:var(--zf-muted);">{{ ev.caption }}</p>
        <ul style="margin:4px 0 0;padding-left:18px;font-size:12.5px;color:var(--zf-muted);">
          <li v-for="(lim, i) in ev.limitations" :key="i">{{ lim }}</li>
        </ul>
      </div>
    </div>

    <div v-if="brandConflicts.length" class="zf-card" style="margin-bottom:20px;border-color:#F59E0B;">
      <h3 style="margin:0 0 8px;font-size:16px;color:var(--zf-warn-text);">本品牌已登记资料冲突与口径说明</h3>
      <ul style="margin:0;padding-left:18px;font-size:13.5px;line-height:1.65;">
        <li v-for="c in brandConflicts" :key="c.conflictId" style="margin-bottom:6px;">
          <strong>{{ c.summary }}</strong><br />
          <span style="color:var(--zf-muted);">处理口径：{{ c.resolution }}</span>
        </li>
      </ul>
    </div>

    <div id="conditions" class="zf-card" style="margin-bottom:20px;">
      <h3 style="margin:0 0 8px;font-size:16px;">{{ brand.name }} 购买前核查要点</h3>
      <ul style="margin:0;padding-left:18px;font-size:13.5px;line-height:1.7;">
        <li>在售核验：{{ brand.verificationStatus }}（以 {{ brand.name }} 官网实时结账页为准）</li>
        <li>软件门槛：{{ brand.clientSummary || '需核对官方订阅格式' }}</li>
        <li>核心限制：{{ brand.limitsSummary || '购买前核对设备数、重置周期与退款说明' }}</li>
      </ul>
    </div>

    <div v-if="brandQAs.length" id="faq">
      <h2>{{ brand.name }} 常见问题（AEO 事实问答）</h2>
      <div v-for="qa in brandQAs" :key="qa.questionId" class="zf-card" style="margin-bottom:10px;padding:14px 16px;">
        <h3 style="margin:0 0 6px;font-size:15px;color:var(--zf-primary);">{{ qa.question }}</h3>
        <p style="margin:0;font-size:13.5px;line-height:1.65;color:var(--zf-ink);">{{ qa.answer }}</p>
      </div>
    </div>
  </div>
</template>
