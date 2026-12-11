<script setup lang="ts">
import { computed, onMounted, ref } from 'vue';
import { plans, BILLING_CYCLE_LABELS, RESET_PERIOD_LABELS } from '../utils/catalog';
import { calculateZReceipt, type ReceiptInput } from '../utils/calculators';

const STORAGE_KEY = 'zjc_receipt_saved_v1';

const selectedPlanId = ref<string>('guangsuyun-p06');
const billingCycle = ref<ReceiptInput['billingCycle']>('yearly');
const actualPayment = ref<number>(99);
const trafficGB = ref<number>(69);
const trafficResetPeriod = ref<ReceiptInput['trafficResetPeriod']>('monthly');
const expectedMonthlyUsageGB = ref<number>(50);
const discountRate = ref<number>(1);
const clientAppCost = ref<number>(0);
const otherExtraCost = ref<number>(0);
const copyStatus = ref<string>('');
const savedReceipts = ref<Array<{ title: string; summary: string; at: string }>>([]);

onMounted(() => {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (raw) savedReceipts.value = JSON.parse(raw);
  } catch {
    // ignore
  }
});

function loadPlan() {
  if (selectedPlanId.value === 'custom') return;
  const p = plans.find((x) => x.planId === selectedPlanId.value);
  if (!p) return;
  billingCycle.value = p.billingCycle;
  actualPayment.value = p.price ?? 0;
  trafficGB.value = p.trafficGB ?? 0;
  trafficResetPeriod.value = p.trafficResetPeriod;
  discountRate.value = 1;
}

const result = computed(() =>
  calculateZReceipt({
    billingCycle: billingCycle.value,
    actualPayment: Number(actualPayment.value),
    trafficGB: trafficGB.value > 0 ? Number(trafficGB.value) : null,
    trafficResetPeriod: trafficResetPeriod.value,
    expectedMonthlyUsageGB: expectedMonthlyUsageGB.value > 0 ? Number(expectedMonthlyUsageGB.value) : null,
    discountRate: Number(discountRate.value),
    clientAppCost: Number(clientAppCost.value),
    otherExtraCost: Number(otherExtraCost.value),
  })
);

const readableText = computed(() => {
  const planObj = plans.find((x) => x.planId === selectedPlanId.value);
  const label = selectedPlanId.value === 'custom' ? '自定义输入方案' : `${planObj?.brandName} · ${planObj?.name}`;
  if (!result.value.valid) return `${label}：输入待修正（${result.value.error}）`;
  return [
    `【Z-Receipt 网络消费成本清单】${label}`,
    `首次实际支付：¥${result.value.firstPayment}（折后：¥${result.value.discountedPayment}）`,
    `付款周期：${BILLING_CYCLE_LABELS[billingCycle.value] || billingCycle.value}｜流量重置：${RESET_PERIOD_LABELS[trafficResetPeriod.value] || trafficResetPeriod.value}`,
    `折合月价：${result.value.monthlyEquivalent !== null ? `¥${result.value.monthlyEquivalent}/月` : '不适用'}`,
    `预计年度支出：${result.value.projectedAnnualCost !== null ? `¥${result.value.projectedAnnualCost}/年` : '不适用（按实际用量）'}`,
    `名义每GB成本：${result.value.nominalCostPerGB !== null ? `¥${result.value.nominalCostPerGB}/GB` : '未知'}`,
    result.value.estimatedMonthsForOneTime !== null
      ? `一次性预计可用月数（按${expectedMonthlyUsageGB.value}GB/月）：约 ${result.value.estimatedMonthsForOneTime} 个月`
      : null,
    `独立客户端/附加费合计：¥${(Number(clientAppCost.value) || 0) + (Number(otherExtraCost.value) || 0)}`,
    `首周期总开支（含软件）：¥${result.value.totalFirstCycleWithSoftware}`,
  ]
    .filter(Boolean)
    .join('\n');
});

async function copyReceipt() {
  try {
    await navigator.clipboard.writeText(readableText.value);
    copyStatus.value = '已复制到剪贴板';
    setTimeout(() => (copyStatus.value = ''), 2200);
  } catch {
    copyStatus.value = '请手动选中上方文本复制';
  }
}

function saveLocally() {
  const planObj = plans.find((x) => x.planId === selectedPlanId.value);
  const title = selectedPlanId.value === 'custom' ? '自定义测算' : `${planObj?.brandName} · ${planObj?.name}`;
  savedReceipts.value.unshift({
    title,
    summary: `实付 ¥${result.value.discountedPayment ?? '--'} / 首期总计 ¥${result.value.totalFirstCycleWithSoftware ?? '--'}`,
    at: new Date().toISOString().slice(0, 10),
  });
  savedReceipts.value = savedReceipts.value.slice(0, 6);
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(savedReceipts.value));
  } catch {
    // ignore
  }
}
</script>

<template>
  <section class="zf-card" aria-labelledby="zreceipt-heading">
    <div style="margin-bottom:16px;">
      <span class="zf-badge zf-badge-gold">Z-Receipt · 第二独立工程</span>
      <h2 id="zreceipt-heading" style="margin:8px 0 4px;font-size:21px;">
        网络消费成本清单计算器
      </h2>
      <p style="margin:0;font-size:13.5px;color:var(--zf-muted);">
        严格区分实际付款金额、折算月价、名义每 GB 成本与客户端独立软件费；绝不读取个人订阅链接或私人账单。
      </p>
    </div>

    <div class="zf-receipt-layout">
      <div class="zf-receipt-form">
        <label class="zf-field">
          <span>选择已收录套餐或自定义</span>
          <select v-model="selectedPlanId" @change="loadPlan">
            <option value="custom">-- 自定义输入套餐参数 --</option>
            <option v-for="p in plans" :key="p.planId" :value="p.planId">
              {{ p.brandName }} · {{ p.name }}（{{ p.price !== null ? `¥${p.price}` : '未知' }} / {{ BILLING_CYCLE_LABELS[p.billingCycle] || p.billingCycle }}）
            </option>
          </select>
        </label>

        <div class="zf-two-col">
          <label class="zf-field">
            <span>付款周期</span>
            <select v-model="billingCycle">
              <option value="monthly">月付 (1个月)</option>
              <option value="quarterly">季付 (3个月)</option>
              <option value="semi-annual">半年付 (6个月)</option>
              <option value="yearly">年付 (12个月)</option>
              <option value="biennial">两年付 (24个月)</option>
              <option value="triennial">三年付 (36个月)</option>
              <option value="one-time">一次性不限时</option>
            </select>
          </label>
          <label class="zf-field">
            <span>单次付款金额 (CNY)</span>
            <input v-model.number="actualPayment" type="number" min="0" step="0.01" />
          </label>
        </div>

        <div class="zf-two-col">
          <label class="zf-field">
            <span>名义流量额度 (GB)</span>
            <input v-model.number="trafficGB" type="number" min="0" step="1" />
          </label>
          <label class="zf-field">
            <span>流量重置口径</span>
            <select v-model="trafficResetPeriod">
              <option value="monthly">每月重置</option>
              <option value="annual-pool">年度总流量池</option>
              <option value="one-time">一次性总额度</option>
              <option value="daily">每日重置</option>
            </select>
          </label>
        </div>

        <div class="zf-two-col">
          <label class="zf-field">
            <span>折扣系数（1=原价，0.8=8折）</span>
            <input v-model.number="discountRate" type="number" min="0.1" max="1" step="0.05" />
          </label>
          <label class="zf-field">
            <span>预计月用量 (GB，用于估算一次性时长)</span>
            <input v-model.number="expectedMonthlyUsageGB" type="number" min="1" step="5" />
          </label>
        </div>

        <div class="zf-two-col">
          <label class="zf-field">
            <span>客户端软件独立购买费 (CNY)</span>
            <input v-model.number="clientAppCost" type="number" min="0" step="1" placeholder="如 Shadowrocket 约¥21" />
          </label>
          <label class="zf-field">
            <span>其他附加成本 (CNY)</span>
            <input v-model.number="otherExtraCost" type="number" min="0" step="1" />
          </label>
        </div>
      </div>

      <div class="zf-receipt-output">
        <div v-if="!result.valid" class="zf-badge zf-badge-fail" style="margin-bottom:10px;">
          {{ result.error }}
        </div>
        <div v-else>
          <div style="font-size:12px;letter-spacing:0.06em;color:var(--zf-muted);font-weight:700;">
            Z-RECEIPT 消费明细清单（估算）
          </div>
          <div class="zf-receipt-rows tabular-nums">
            <div><span>首次实际支付（折前）</span><strong>¥{{ result.firstPayment }}</strong></div>
            <div><span>优惠后实际支付</span><strong>¥{{ result.discountedPayment }}</strong></div>
            <div><span>折合月价（非实际月付）</span><strong>{{ result.monthlyEquivalent !== null ? `¥${result.monthlyEquivalent}/月` : '不适用' }}</strong></div>
            <div><span>预计年度连续支出</span><strong>{{ result.projectedAnnualCost !== null ? `¥${result.projectedAnnualCost}/年` : '视消耗而定' }}</strong></div>
            <div><span>名义每 GB 成本</span><strong>{{ result.nominalCostPerGB !== null ? `¥${result.nominalCostPerGB}/GB` : '未知' }}</strong></div>
            <div v-if="result.estimatedMonthsForOneTime !== null">
              <span>一次性预计可用时长</span><strong>约 {{ result.estimatedMonthsForOneTime }} 个月</strong>
            </div>
            <div><span>独立客户端与附加费</span><strong>¥{{ (Number(clientAppCost) || 0) + (Number(otherExtraCost) || 0) }}</strong></div>
            <div class="zf-receipt-total">
              <span>首周期全部总开支（含软件）</span><strong>¥{{ result.totalFirstCycleWithSoftware }}</strong>
            </div>
          </div>

          <ul style="margin:12px 0;padding-left:18px;font-size:12px;color:var(--zf-muted);line-height:1.6;">
            <li v-for="(note, idx) in result.assumptions" :key="idx">{{ note }}</li>
          </ul>

          <div style="display:flex;flex-wrap:wrap;gap:8px;margin-top:12px;">
            <button type="button" class="zf-btn zf-btn-primary" @click="copyReceipt">复制清单文本</button>
            <button type="button" class="zf-btn" @click="saveLocally">保存本地记录</button>
            <span v-if="copyStatus" style="font-size:12.5px;color:var(--zf-ok-text);align-self:center;">{{ copyStatus }}</span>
          </div>
        </div>
      </div>
    </div>

    <div v-if="savedReceipts.length" style="margin-top:16px;padding-top:14px;border-top:1px solid var(--zf-border);">
      <div style="font-size:12.5px;font-weight:700;color:var(--zf-muted);margin-bottom:6px;">本地保存记录：</div>
      <div style="display:flex;flex-wrap:wrap;gap:8px;">
        <span v-for="(item, idx) in savedReceipts" :key="idx" class="zf-badge zf-badge-primary">
          {{ item.title }} · {{ item.summary }} ({{ item.at }})
        </span>
      </div>
    </div>
  </section>
</template>

<style scoped>
.zf-receipt-layout {
  display: grid;
  grid-template-columns: 1.1fr 0.9fr;
  gap: 20px;
}

@media (max-width: 860px) {
  .zf-receipt-layout {
    grid-template-columns: 1fr;
  }
}

.zf-receipt-form {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.zf-two-col {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

@media (max-width: 520px) {
  .zf-two-col {
    grid-template-columns: 1fr;
  }
}

.zf-field {
  display: flex;
  flex-direction: column;
  gap: 5px;
  font-size: 12.5px;
  font-weight: 600;
}

.zf-field select,
.zf-field input {
  width: 100%;
  box-sizing: border-box;
  padding: 8px 10px;
  border: 1px solid var(--zf-border);
  border-radius: 8px;
  background: var(--zf-surface);
  color: var(--zf-ink);
  font-size: 13.5px;
  font-weight: 400;
}

.zf-receipt-output {
  background: var(--zf-bg);
  border: 1px solid var(--zf-border);
  border-radius: 12px;
  padding: 16px;
}

.zf-receipt-rows > div {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 7px 0;
  border-bottom: 1px dashed var(--zf-border);
  font-size: 13.5px;
}

.zf-receipt-total {
  border-bottom: none !important;
  padding-top: 10px !important;
  font-size: 15px !important;
  color: var(--zf-primary);
}
</style>
