<script setup lang="ts">
import { computed, ref } from 'vue';
import {
  brands,
  plans,
  BILLING_CYCLE_LABELS,
  RESET_PERIOD_LABELS,
  type PlanRecord,
  type BrandRecord,
} from '../utils/catalog';

const props = withDefaults(
  defineProps<{
    compact?: boolean;
  }>(),
  { compact: false }
);

const billingCycle = ref<string>('all');
const maxBudget = ref<string>('');
const minMonthlyTraffic = ref<string>('');
const minOneTimeTraffic = ref<string>('');
const clientNeed = ref<string>('all'); // all | third-party | custom
const routeNeed = ref<string>('all'); // all | IEPL | IPLC | BGP | VLESS | Trojan | Shadowsocks
const excludeHistorical = ref<boolean>(true);
const verifiedOnly = ref<boolean>(false);
const sortBy = ref<'original' | 'price-asc' | 'monthly-eq-asc' | 'per-gb-asc'>('original');
const showUnmatched = ref<boolean>(false);

const brandMap = new Map<string, BrandRecord>(brands.map((b) => [b.brandId, b]));

interface EvaluatedPlan {
  plan: PlanRecord;
  brand: BrandRecord;
  status: 'matched' | 'partial' | 'unmatched';
  reasons: string[];
  unknowns: string[];
}

const evaluated = computed<EvaluatedPlan[]>(() => {
  const budgetVal = maxBudget.value !== '' ? Number(maxBudget.value) : null;
  const minMoGb = minMonthlyTraffic.value !== '' ? Number(minMonthlyTraffic.value) : null;
  const minOneGb = minOneTimeTraffic.value !== '' ? Number(minOneTimeTraffic.value) : null;

  const list: EvaluatedPlan[] = plans.map((plan) => {
    const brand = brandMap.get(plan.brandId)!;
    const reasons: string[] = [];
    const unknowns: string[] = [];
    let failed = false;

    if (excludeHistorical.value && (brand.isHistorical || plan.saleStatus === 'historical')) {
      failed = true;
      reasons.push('属于历史档案或限时款，已按条件排除');
    }

    if (verifiedOnly.value && plan.saleStatus !== 'verified') {
      failed = true;
      reasons.push('尚未完成外网实时在售核验（当前状态：' + plan.saleStatus + '）');
    }

    if (billingCycle.value !== 'all') {
      if (plan.billingCycle === 'unknown') {
        unknowns.push('付款周期未知');
      } else if (plan.billingCycle !== billingCycle.value) {
        failed = true;
        reasons.push(`付款周期为 ${BILLING_CYCLE_LABELS[plan.billingCycle] || plan.billingCycle}`);
      }
    }

    if (budgetVal !== null && !Number.isNaN(budgetVal) && budgetVal >= 0) {
      if (plan.price === null) {
        unknowns.push('实际付款金额未知');
      } else if (plan.price > budgetVal) {
        failed = true;
        reasons.push(`实际付款 ¥${plan.price} 超出预算 ¥${budgetVal}`);
      }
    }

    if (minMoGb !== null && !Number.isNaN(minMoGb) && minMoGb > 0) {
      if (plan.trafficResetPeriod === 'one-time') {
        failed = true;
        reasons.push('属于一次性流量包（非月度重置额度）');
      } else if (plan.trafficGB === null) {
        unknowns.push('流量额度未知（如部分缺失字段）');
      } else if (plan.trafficResetPeriod === 'unknown') {
        unknowns.push('流量重置周期未注明');
      } else {
        const monthlyQuota =
          plan.trafficResetPeriod === 'annual-pool' ? plan.trafficGB / 12 : plan.trafficGB;
        if (monthlyQuota < minMoGb) {
          failed = true;
          reasons.push(`月度可用参考 ${Math.round(monthlyQuota)}GB 低于 ${minMoGb}GB`);
        }
      }
    }

    if (minOneGb !== null && !Number.isNaN(minOneGb) && minOneGb > 0) {
      if (plan.billingCycle !== 'one-time' && plan.trafficResetPeriod !== 'one-time') {
        failed = true;
        reasons.push('非一次性总流量套餐');
      } else if (plan.trafficGB === null) {
        unknowns.push('一次性总流量未知');
      } else if (plan.trafficGB < minOneGb) {
        failed = true;
        reasons.push(`总流量 ${plan.trafficGB}GB 低于 ${minOneGb}GB`);
      }
    }

    if (clientNeed.value === 'third-party') {
      if (!brand.supportsThirdPartySub) {
        if (brand.clientSummary.includes('未确认') || brand.clientSummary.includes('未知')) {
          unknowns.push('第三方订阅兼容未确认');
        } else {
          failed = true;
          reasons.push('资料未支持第三方订阅（或仅专属客户端）');
        }
      }
    } else if (clientNeed.value === 'custom') {
      if (!brand.hasCustomClient) {
        unknowns.push('是否提供自研/专属客户端待核实');
      }
    }

    if (routeNeed.value !== 'all') {
      const hasTech =
        brand.routes.includes(routeNeed.value) || brand.protocols.includes(routeNeed.value);
      if (!hasTech) {
        if (!brand.routes.length && !brand.protocols.length) {
          unknowns.push(`是否支持 ${routeNeed.value} 资料未注明`);
        } else {
          failed = true;
          reasons.push(`资料未列 ${routeNeed.value}`);
        }
      }
    }

    const status: EvaluatedPlan['status'] = failed
      ? 'unmatched'
      : unknowns.length > 0
      ? 'partial'
      : 'matched';

    return { plan, brand, status, reasons, unknowns };
  });

  if (sortBy.value === 'original') return list;

  return [...list].sort((a, b) => {
    const getVal = (item: EvaluatedPlan): number => {
      if (sortBy.value === 'price-asc') return item.plan.price ?? Number.POSITIVE_INFINITY;
      if (sortBy.value === 'monthly-eq-asc')
        return item.plan.monthlyEquivalent ?? Number.POSITIVE_INFINITY;
      return item.plan.nominalCostPerGB ?? Number.POSITIVE_INFINITY;
    };
    return getVal(a) - getVal(b);
  });
});

const matchedList = computed(() => evaluated.value.filter((e) => e.status === 'matched'));
const partialList = computed(() => evaluated.value.filter((e) => e.status === 'partial'));
const unmatchedList = computed(() => evaluated.value.filter((e) => e.status === 'unmatched'));

const displayLimit = computed(() => (props.compact ? 4 : 60));

function resetFilters() {
  billingCycle.value = 'all';
  maxBudget.value = '';
  minMonthlyTraffic.value = '';
  minOneTimeTraffic.value = '';
  clientNeed.value = 'all';
  routeNeed.value = 'all';
  excludeHistorical.value = true;
  verifiedOnly.value = false;
  sortBy.value = 'original';
}
</script>

<template>
  <section class="zf-card" aria-labelledby="zfinder-heading">
    <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-bottom:14px;">
      <div>
        <span class="zf-badge zf-badge-primary">Z-Finder · 需求查找工作台</span>
        <h2 id="zfinder-heading" style="margin:8px 0 4px;font-size:20px;color:var(--zf-ink);">
          按条件主动筛选 231 条真实套餐记录
        </h2>
        <p style="margin:0;font-size:13px;color:var(--zf-muted);">
          未知字段绝不视作满足条件；不自动生成“最适合你”结论。
        </p>
      </div>
      <button type="button" class="zf-btn" @click="resetFilters">清空条件</button>
    </div>

    <div class="zf-filter-grid">
      <label class="zf-field">
        <span>付款周期</span>
        <select v-model="billingCycle">
          <option value="all">全部周期</option>
          <option value="monthly">月付</option>
          <option value="quarterly">季付</option>
          <option value="semi-annual">半年付</option>
          <option value="yearly">年付</option>
          <option value="one-time">一次性不限时</option>
          <option value="biennial">两年付</option>
          <option value="triennial">三年付</option>
        </select>
      </label>

      <label class="zf-field">
        <span>单次实际付款上限 (CNY)</span>
        <input v-model="maxBudget" type="number" min="0" placeholder="例如 100" />
      </label>

      <label class="zf-field">
        <span>最低月度流量 (GB)</span>
        <input v-model="minMonthlyTraffic" type="number" min="0" placeholder="例如 100" />
      </label>

      <label class="zf-field" v-if="!compact">
        <span>最低一次性总流量 (GB)</span>
        <input v-model="minOneTimeTraffic" type="number" min="0" placeholder="例如 200" />
      </label>

      <label class="zf-field">
        <span>客户端与订阅条件</span>
        <select v-model="clientNeed">
          <option value="all">不限客户端条件</option>
          <option value="third-party">需资料支持第三方订阅 (Clash/Shadowrocket)</option>
          <option value="custom">提供自研/专属客户端</option>
        </select>
      </label>

      <label class="zf-field">
        <span>线路或协议资料</span>
        <select v-model="routeNeed">
          <option value="all">不限线路与协议</option>
          <option value="IEPL">IEPL 专线</option>
          <option value="IPLC">IPLC 专线</option>
          <option value="BGP">BGP 调度</option>
          <option value="VLESS">VLESS 协议</option>
          <option value="Trojan">Trojan 协议</option>
          <option value="Shadowsocks">Shadowsocks 协议</option>
        </select>
      </label>

      <label class="zf-field" v-if="!compact">
        <span>手动排序方式</span>
        <select v-model="sortBy">
          <option value="original">默认：原始收录稳定顺序</option>
          <option value="price-asc">单次实际付款（从低到高）</option>
          <option value="monthly-eq-asc">折合月价（从低到高，含null排后）</option>
          <option value="per-gb-asc">名义每GB成本（从低到高）</option>
        </select>
      </label>
    </div>

    <div style="display:flex;flex-wrap:wrap;gap:14px;margin:12px 0 16px;font-size:13px;">
      <label style="display:inline-flex;align-items:center;gap:6px;cursor:pointer;">
        <input v-model="excludeHistorical" type="checkbox" />
        <span>排除历史档案与限时款（{{ brands.filter((b) => b.isHistorical).length }} 家历史品牌）</span>
      </label>
      <label style="display:inline-flex;align-items:center;gap:6px;cursor:pointer;">
        <input v-model="verifiedOnly" type="checkbox" />
        <span>仅显示已完成外部在售核验的套餐（当前：0 条）</span>
      </label>
    </div>

    <div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:14px;">
      <span class="zf-badge zf-badge-ok">符合已知条件：{{ matchedList.length }} 条</span>
      <span class="zf-badge zf-badge-warn">部分条件待核实：{{ partialList.length }} 条</span>
      <span class="zf-badge zf-badge-unknown">不符合条件：{{ unmatchedList.length }} 条</span>
    </div>

    <div v-if="matchedList.length === 0 && partialList.length === 0" class="zf-empty-box">
      <strong>当前筛选条件下暂无符合或部分待核实的套餐记录。</strong>
      <p style="margin:6px 0 12px;font-size:13px;color:var(--zf-muted);">
        提示：若勾选了“仅显示已完成外部在售核验”，由于本地资料包尚未执行外网实时下单核验，核验数为 0；您也可以放宽预算或周期后重新查找。
      </p>
      <button type="button" class="zf-btn zf-btn-primary" @click="resetFilters">恢复全部记录</button>
    </div>

    <div v-if="matchedList.length > 0" class="zf-table-wrap">
      <table class="zf-table">
        <thead>
          <tr>
            <th>品牌 / 套餐</th>
            <th>实际付款</th>
            <th v-if="!compact">周期</th>
            <th>流量与重置</th>
            <th v-if="!compact">名义折算</th>
            <th>状态{{ compact ? '' : '与来源' }}</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in matchedList.slice(0, displayLimit)" :key="item.plan.planId">
            <td>
              <a :href="item.brand.canonicalUrl" style="font-weight:700;color:var(--zf-primary);text-decoration:none;">
                {{ item.brand.name }}
              </a>
              <div style="font-size:12.5px;color:var(--zf-ink);margin-top:2px;">{{ item.plan.name }}</div>
            </td>
            <td class="tabular-nums" style="font-weight:700;white-space:nowrap;">
              {{ item.plan.price !== null ? `¥${item.plan.price}` : '未知' }}
              <div v-if="compact" style="font-size:11.5px;font-weight:400;color:var(--zf-muted);">
                {{ BILLING_CYCLE_LABELS[item.plan.billingCycle] || item.plan.billingCycle }}
              </div>
            </td>
            <td v-if="!compact">{{ BILLING_CYCLE_LABELS[item.plan.billingCycle] || item.plan.billingCycle }}</td>
            <td class="tabular-nums">
              {{ item.plan.trafficGB !== null ? `${item.plan.trafficGB} GB` : '未知' }}
              <div style="font-size:12px;color:var(--zf-muted);">
                {{ RESET_PERIOD_LABELS[item.plan.trafficResetPeriod] || '待核实' }}
              </div>
            </td>
            <td v-if="!compact" class="tabular-nums" style="font-size:12.5px;">
              <div v-if="item.plan.monthlyEquivalent !== null">折合 ¥{{ item.plan.monthlyEquivalent }}/月</div>
              <div v-if="item.plan.nominalCostPerGB !== null" style="color:var(--zf-muted);">
                约 ¥{{ item.plan.nominalCostPerGB }}/GB
              </div>
              <span v-if="item.plan.monthlyEquivalent === null && item.plan.nominalCostPerGB === null">不可折算</span>
            </td>
            <td>
              <span class="zf-badge zf-badge-unknown">
                {{ item.plan.saleStatus === 'historical' ? '历史记录' : '在售待核' }}
              </span>
              <div v-if="!compact" style="font-size:11.5px;color:var(--zf-muted);margin-top:4px;">V2.2 #{{ item.plan.sourceLine }}</div>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div v-if="!compact && partialList.length > 0" style="margin-top:18px;">
      <h3 style="font-size:15px;margin:0 0 8px;color:var(--zf-warn-text);">
        部分条件待核实（{{ partialList.length }} 条 · 存在未知字段，未自动判为满足）
      </h3>
      <div class="zf-table-wrap">
        <table class="zf-table">
          <thead>
            <tr>
              <th>品牌 / 套餐</th>
              <th>实际付款</th>
              <th>未知字段说明</th>
              <th>品牌详情</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in partialList.slice(0, 25)" :key="item.plan.planId">
              <td>{{ item.brand.name }} · {{ item.plan.name }}</td>
              <td class="tabular-nums">{{ item.plan.price !== null ? `¥${item.plan.price}` : '未知' }}</td>
              <td style="font-size:12.5px;color:var(--zf-warn-text);">{{ item.unknowns.join('；') }}</td>
              <td><a :href="item.brand.canonicalUrl">查看核查</a></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div v-if="!compact && unmatchedList.length > 0" style="margin-top:16px;">
      <button type="button" class="zf-btn" @click="showUnmatched = !showUnmatched">
        {{ showUnmatched ? '隐藏不符合条件记录' : `展开不符合条件记录 (${unmatchedList.length})` }}
      </button>
      <div v-if="showUnmatched" class="zf-table-wrap" style="margin-top:10px;">
        <table class="zf-table">
          <thead>
            <tr>
              <th>品牌 / 套餐</th>
              <th>未匹配原因</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="item in unmatchedList.slice(0, 40)" :key="item.plan.planId">
              <td>{{ item.brand.name }} · {{ item.plan.name }}</td>
              <td style="font-size:12.5px;color:var(--zf-muted);">{{ item.reasons.join('；') }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div v-if="compact" style="margin-top:12px;display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;">
      <span style="font-size:12.5px;color:var(--zf-muted);">工作台摘要仅展示前 {{ displayLimit }} 条结果</span>
      <a href="/find/" class="zf-btn zf-btn-accent">进入完整 Z-Finder 工作台 ({{ matchedList.length }} 条) →</a>
    </div>
  </section>
</template>

<style scoped>
.zf-filter-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
  gap: 10px;
}

.zf-field {
  display: flex;
  flex-direction: column;
  gap: 5px;
  font-size: 12.5px;
  font-weight: 600;
  color: var(--zf-ink);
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

.zf-empty-box {
  padding: 20px;
  border-radius: 12px;
  border: 1px dashed var(--zf-border-strong);
  background: var(--zf-bg);
  text-align: center;
}
</style>
