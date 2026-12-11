<script setup lang="ts">
import { computed, ref } from 'vue';
import { calculateShortDramaCost, type ShortDramaCostInput } from '../utils/calculators';

const episodes = ref<number>(1);
const finishedSecondsPerEpisode = ref<number>(60);
const retakeMultiplier = ref<number>(3);
const billingMode = ref<ShortDramaCostInput['billingMode']>('per-second');
const unitPrice = ref<number>(0.5);
const creditsPerFinishedSecond = ref<number>(5);
const generationsPerEpisode = ref<number>(18);
const membershipAllocated = ref<number>(0);
const includeMembershipInTotal = ref<boolean>(true);
const audioCost = ref<number>(10);
const assetCost = ref<number>(5);
const laborCost = ref<number>(60);
const otherCost = ref<number>(0);

const result = computed(() =>
  calculateShortDramaCost({
    episodes: Number(episodes.value),
    finishedSecondsPerEpisode: Number(finishedSecondsPerEpisode.value),
    retakeMultiplier: Number(retakeMultiplier.value),
    billingMode: billingMode.value,
    unitPrice: Number(unitPrice.value),
    creditsPerFinishedSecond: Number(creditsPerFinishedSecond.value),
    generationsPerEpisode: Number(generationsPerEpisode.value),
    membershipAllocated: Number(membershipAllocated.value),
    audioCost: Number(audioCost.value),
    assetCost: Number(assetCost.value),
    laborCost: Number(laborCost.value),
    otherCost: Number(otherCost.value),
    includeMembershipInTotal: includeMembershipInTotal.value,
  })
);
</script>

<template>
  <section class="zf-card" aria-labelledby="sd-cost-heading">
    <div style="margin-bottom:14px;">
      <span class="zf-badge zf-badge-gold">假设示例预算工具 · 非平台实际报价</span>
      <h2 id="sd-cost-heading" style="margin:8px 0 4px;font-size:21px;">
        AI 短剧与漫剧制作预算计算器
      </h2>
      <p style="margin:0;font-size:13.5px;color:var(--zf-muted);">
        默认数值仅作公式演示（单集60秒、返工系数3、示例0.5元/秒），实际计费以具体平台当前积分/货币规则为准。
      </p>
    </div>

    <div class="zf-sd-calc-grid">
      <div style="display:flex;flex-direction:column;gap:10px;">
        <div class="zf-two">
          <label class="zf-field">
            <span>短剧集数</span>
            <input v-model.number="episodes" type="number" min="1" step="1" />
          </label>
          <label class="zf-field">
            <span>每集成片目标时长 (秒)</span>
            <input v-model.number="finishedSecondsPerEpisode" type="number" min="1" step="5" />
          </label>
        </div>

        <div class="zf-two">
          <label class="zf-field">
            <span>生成及返工系数 (≥1)</span>
            <input v-model.number="retakeMultiplier" type="number" min="1" step="0.5" />
          </label>
          <label class="zf-field">
            <span>视频计费口径</span>
            <select v-model="billingMode">
              <option value="per-second">按生成秒数计费 (元/秒)</option>
              <option value="per-credit">按积分换算 (需明确单积分金额)</option>
              <option value="per-generation">按生成次数计费 (元/次)</option>
              <option value="subscription-only">仅会员包月额度 (不额外按量付费)</option>
            </select>
          </label>
        </div>

        <div class="zf-two" v-if="billingMode !== 'subscription-only'">
          <label class="zf-field">
            <span>
              {{ billingMode === 'per-second' ? '每秒生成单价 (CNY)' : billingMode === 'per-credit' ? '单积分折合金额 (CNY)' : '单次生成费用 (CNY)' }}
            </span>
            <input v-model.number="unitPrice" type="number" min="0" step="0.01" />
          </label>
          <label class="zf-field" v-if="billingMode === 'per-credit'">
            <span>每秒消耗积分数 (未知请先核实官网)</span>
            <input v-model.number="creditsPerFinishedSecond" type="number" min="0" step="1" />
          </label>
          <label class="zf-field" v-if="billingMode === 'per-generation'">
            <span>单集预计生成次数（含废片）</span>
            <input v-model.number="generationsPerEpisode" type="number" min="1" step="1" />
          </label>
        </div>

        <div class="zf-two">
          <label class="zf-field">
            <span>会员月费分摊 (CNY)</span>
            <input v-model.number="membershipAllocated" type="number" min="0" step="1" />
          </label>
          <label class="zf-field">
            <span>配音与音乐授权费用 (CNY)</span>
            <input v-model.number="audioCost" type="number" min="0" step="1" />
          </label>
        </div>

        <div class="zf-two">
          <label class="zf-field">
            <span>素材授权费用 (CNY)</span>
            <input v-model.number="assetCost" type="number" min="0" step="1" />
          </label>
          <label class="zf-field">
            <span>人工剪辑与编导成本 (CNY)</span>
            <input v-model.number="laborCost" type="number" min="0" step="10" />
          </label>
        </div>

        <div class="zf-two">
          <label class="zf-field">
            <span>其他费用 (CNY)</span>
            <input v-model.number="otherCost" type="number" min="0" step="1" />
          </label>
          <label style="display:flex;align-items:center;gap:6px;font-size:12.5px;margin-top:20px;cursor:pointer;">
            <input v-model="includeMembershipInTotal" type="checkbox" />
            <span>将“会员分摊”计入总预算（若按量单价已含会员请取消勾选防重复）</span>
          </label>
        </div>
      </div>

      <div style="background:var(--zf-bg);border:1px solid var(--zf-border);border-radius:12px;padding:16px;">
        <div v-if="!result.valid" class="zf-badge zf-badge-fail">{{ result.error }}</div>
        <div v-else class="tabular-nums">
          <div style="font-size:12px;font-weight:700;color:var(--zf-muted);margin-bottom:8px;">
            估算预算输出（假设示例，非收益预测）
          </div>
          <div class="zf-cost-line"><span>成片总时长</span><strong>{{ result.totalFinishedSeconds }} 秒</strong></div>
          <div class="zf-cost-line"><span>预计计费生成时长</span><strong>{{ result.estimatedGeneratedSeconds }} 秒</strong></div>
          <div class="zf-cost-line"><span>视频生成预算</span><strong>¥{{ result.videoGenerationBudget }}</strong></div>
          <div class="zf-cost-line"><span>总预算（不重复计入）</span><strong style="color:var(--zf-primary);font-size:18px;">¥{{ result.totalBudget }}</strong></div>
          <div class="zf-cost-line" style="border-bottom:none;"><span>平均每集成本</span><strong>¥{{ result.avgCostPerEpisode }} / 集</strong></div>

          <ul style="margin:10px 0 0;padding-left:18px;font-size:12px;color:var(--zf-muted);line-height:1.6;">
            <li v-for="(n, idx) in result.notes" :key="idx">{{ n }}</li>
          </ul>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.zf-sd-calc-grid {
  display: grid;
  grid-template-columns: 1.15fr 0.85fr;
  gap: 18px;
}

@media (max-width: 860px) {
  .zf-sd-calc-grid {
    grid-template-columns: 1fr;
  }
}

.zf-two {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

@media (max-width: 520px) {
  .zf-two {
    grid-template-columns: 1fr;
  }
}

.zf-field {
  display: flex;
  flex-direction: column;
  gap: 4px;
  font-size: 12.5px;
  font-weight: 600;
}

.zf-field input,
.zf-field select {
  width: 100%;
  box-sizing: border-box;
  padding: 8px 10px;
  border: 1px solid var(--zf-border);
  border-radius: 8px;
  background: var(--zf-surface);
  font-size: 13.5px;
}

.zf-cost-line {
  display: flex;
  justify-content: space-between;
  padding: 8px 0;
  border-bottom: 1px dashed var(--zf-border);
  font-size: 13.5px;
}
</style>
