<script setup lang="ts">
import { computed, onMounted, ref } from 'vue';
import {
  brands,
  plans,
  getPlansForBrand,
  getEvidenceForBrand,
  BILLING_CYCLE_LABELS,
  RESET_PERIOD_LABELS,
} from '../utils/catalog';

const STORAGE_KEY = 'zjc_compare_selection_v1';
const selectedBrandIds = ref<string[]>(['guangsuyun', 'twilight', 'xingdaomeng', 'roxi']);
const selectedPlanMap = ref<Record<string, string>>({});

onMounted(() => {
  try {
    const saved = localStorage.getItem(STORAGE_KEY);
    if (saved) {
      const parsed = JSON.parse(saved);
      if (Array.isArray(parsed) && parsed.length >= 2 && parsed.length <= 4) {
        selectedBrandIds.value = parsed;
      }
    }
  } catch {
    // ignore storage errors
  }
  syncDefaultPlans();
});

function syncDefaultPlans() {
  for (const bid of selectedBrandIds.value) {
    if (!selectedPlanMap.value[bid]) {
      const bPlans = getPlansForBrand(bid);
      if (bPlans.length) selectedPlanMap.value[bid] = bPlans[0].planId;
    }
  }
}

function saveSelection() {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(selectedBrandIds.value));
  } catch {
    // ignore
  }
}

function toggleBrand(brandId: string) {
  const idx = selectedBrandIds.value.indexOf(brandId);
  if (idx >= 0) {
    if (selectedBrandIds.value.length <= 2) return;
    selectedBrandIds.value.splice(idx, 1);
  } else {
    if (selectedBrandIds.value.length >= 4) {
      selectedBrandIds.value.shift();
    }
    selectedBrandIds.value.push(brandId);
    syncDefaultPlans();
  }
  saveSelection();
}

function resetCompare() {
  selectedBrandIds.value = ['guangsuyun', 'twilight', 'xingdaomeng', 'roxi'];
  selectedPlanMap.value = {};
  syncDefaultPlans();
  saveSelection();
}

const comparedColumns = computed(() => {
  return selectedBrandIds.value
    .map((bid) => {
      const brand = brands.find((b) => b.brandId === bid);
      if (!brand) return null;
      const bPlans = getPlansForBrand(bid);
      const chosenPlanId = selectedPlanMap.value[bid] || bPlans[0]?.planId;
      const plan = bPlans.find((p) => p.planId === chosenPlanId) || bPlans[0] || null;
      const ev = getEvidenceForBrand(bid);
      return { brand, bPlans, plan, ev };
    })
    .filter((x): x is NonNullable<typeof x> => x !== null);
});
</script>

<template>
  <section class="zf-card" aria-labelledby="zcompare-heading">
    <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:flex-start;gap:12px;margin-bottom:14px;">
      <div>
        <span class="zf-badge zf-badge-primary">Z-Compare · 品牌与套餐横向比较</span>
        <h2 id="zcompare-heading" style="margin:8px 0 4px;font-size:21px;">
          主动选择 2–4 个品牌与具体套餐同口径对照
        </h2>
        <p style="margin:0;font-size:13.5px;color:var(--zf-muted);">
          已选 {{ selectedBrandIds.length }}/4 个品牌。不同付款周期、不同测试环境及历史记录分栏对照，不输出虚构综合评分或自动购买结论。
        </p>
      </div>
      <button type="button" class="zf-btn" @click="resetCompare">重置默认对照</button>
    </div>

    <div style="margin-bottom:16px;">
      <div style="font-size:12.5px;font-weight:700;color:var(--zf-muted);margin-bottom:8px;">
        点击切换比较品牌（2–4 家，配置自动保存在本地浏览器）：
      </div>
      <div style="display:flex;flex-wrap:wrap;gap:6px;">
        <button
          v-for="b in brands"
          :key="b.brandId"
          type="button"
          class="zf-chip"
          :class="{ 'is-selected': selectedBrandIds.includes(b.brandId) }"
          @click="toggleBrand(b.brandId)"
        >
          {{ b.name }}
          <span v-if="b.isHistorical" style="font-size:11px;opacity:0.75;">(历史)</span>
        </button>
      </div>
    </div>

    <div class="zf-table-wrap">
      <table class="zf-table">
        <thead>
          <tr>
            <th style="min-width:140px;">对比维度</th>
            <th v-for="col in comparedColumns" :key="col.brand.brandId" style="min-width:210px;">
              <a :href="col.brand.canonicalUrl" style="color:var(--zf-primary);text-decoration:none;font-size:15px;">
                {{ col.brand.name }}
              </a>
              <div style="margin-top:6px;">
                <select
                  v-model="selectedPlanMap[col.brand.brandId]"
                  aria-label="选择对比套餐"
                  style="width:100%;padding:5px 8px;border:1px solid var(--zf-border);border-radius:6px;font-size:12.5px;font-weight:500;"
                >
                  <option v-for="p in col.bPlans" :key="p.planId" :value="p.planId">
                    {{ p.name }}（{{ p.price !== null ? `¥${p.price}` : '未知' }}）
                  </option>
                </select>
              </div>
            </th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td><strong>单次实际付款</strong></td>
            <td v-for="col in comparedColumns" :key="col.brand.brandId" class="tabular-nums">
              <strong style="font-size:16px;color:var(--zf-primary);">
                {{ col.plan?.price !== null && col.plan?.price !== undefined ? `¥${col.plan.price}` : '未知' }}
              </strong>
            </td>
          </tr>
          <tr>
            <td><strong>付款周期</strong></td>
            <td v-for="col in comparedColumns" :key="col.brand.brandId">
              {{ col.plan ? BILLING_CYCLE_LABELS[col.plan.billingCycle] || col.plan.billingCycle : '未知' }}
            </td>
          </tr>
          <tr>
            <td><strong>折合月价</strong></td>
            <td v-for="col in comparedColumns" :key="col.brand.brandId" class="tabular-nums">
              {{ col.plan?.monthlyEquivalent !== null && col.plan?.monthlyEquivalent !== undefined ? `¥${col.plan.monthlyEquivalent}/月（按周期折算）` : '不适用/未知' }}
            </td>
          </tr>
          <tr>
            <td><strong>名义流量与重置</strong></td>
            <td v-for="col in comparedColumns" :key="col.brand.brandId" class="tabular-nums">
              <span v-if="col.plan?.trafficGB !== null && col.plan?.trafficGB !== undefined">
                {{ col.plan.trafficGB }} GB（{{ RESET_PERIOD_LABELS[col.plan.trafficResetPeriod] || '待核' }}）
              </span>
              <span v-else>缺失/未知</span>
            </td>
          </tr>
          <tr>
            <td><strong>名义每 GB 成本</strong></td>
            <td v-for="col in comparedColumns" :key="col.brand.brandId" class="tabular-nums">
              {{ col.plan?.nominalCostPerGB !== null && col.plan?.nominalCostPerGB !== undefined ? `约 ¥${col.plan.nominalCostPerGB} / GB` : '不可计算' }}
            </td>
          </tr>
          <tr>
            <td><strong>线路与协议资料</strong></td>
            <td v-for="col in comparedColumns" :key="col.brand.brandId" style="font-size:12.5px;">
              <div>线路：{{ col.brand.routes.length ? col.brand.routes.join(' / ') : '未知' }}</div>
              <div>协议：{{ col.brand.protocols.length ? col.brand.protocols.join(' / ') : '未知' }}</div>
            </td>
          </tr>
          <tr>
            <td><strong>客户端与订阅</strong></td>
            <td v-for="col in comparedColumns" :key="col.brand.brandId" style="font-size:12.5px;">
              {{ col.brand.clientSummary || '待核实' }}
            </td>
          </tr>
          <tr>
            <td><strong>优惠码与条件</strong></td>
            <td v-for="col in comparedColumns" :key="col.brand.brandId" style="font-size:12.5px;">
              <div>优惠码：{{ col.brand.couponCode || '暂无确认' }}</div>
            </td>
          </tr>
          <tr>
            <td><strong>性能与截图证据</strong></td>
            <td v-for="col in comparedColumns" :key="col.brand.brandId" style="font-size:12.5px;">
              <div v-if="col.ev.length">
                <span class="zf-badge zf-badge-ok">{{ col.ev.length }} 张原始截图（review-required）</span>
              </div>
              <div v-else-if="col.brand.performanceTextLog && !col.brand.performanceTextLog.includes('无本站')">
                {{ col.brand.performanceTextLog }}
              </div>
              <div v-else>无原始测速截图（待实测）</div>
            </td>
          </tr>
          <tr>
            <td><strong>AI / 流媒体资料声明</strong></td>
            <td v-for="col in comparedColumns" :key="col.brand.brandId" style="font-size:12.5px;">
              {{ col.brand.availabilityVendorClaim || '资料未提供' }}
            </td>
          </tr>
          <tr>
            <td><strong>限制与风险提示</strong></td>
            <td v-for="col in comparedColumns" :key="col.brand.brandId" style="font-size:12.5px;color:var(--zf-warn-text);">
              {{ col.brand.limitsSummary || '购买前需核对官网当前在售状态与退款条件' }}
            </td>
          </tr>
        </tbody>
      </table>
    </div>
  </section>
</template>

<style scoped>
.zf-chip {
  padding: 5px 10px;
  border-radius: 8px;
  border: 1px solid var(--zf-border);
  background: var(--zf-surface);
  color: var(--zf-ink);
  font-size: 12.5px;
  cursor: pointer;
}

.zf-chip.is-selected {
  background: var(--zf-primary);
  border-color: var(--zf-primary);
  color: #FFFFFF;
  font-weight: 600;
}
</style>
