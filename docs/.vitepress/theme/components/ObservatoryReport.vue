<script setup lang="ts">
import { computed } from 'vue';
import { brands, getPlansForBrand, getEvidenceForBrand, facts } from '../utils/catalog';

const props = withDefaults(
  defineProps<{
    brandId?: string;
    mode?: 'brand-observatory' | 'pricing-compare' | 'network-topology' | 'gsy-text-history';
  }>(),
  { brandId: 'guangsuyun', mode: 'brand-observatory' }
);

const brand = computed(() => brands.find((b) => b.brandId === props.brandId) || brands[0]);
const brandPlans = computed(() => getPlansForBrand(brand.value.brandId));
const brandEvidence = computed(() => getEvidenceForBrand(brand.value.brandId));
const brandFactsCount = computed(() => facts.filter((f) => f.entityId === brand.value.brandId).length);

const gsyTextMetrics = [
  { region: '香港 (HK)', rttMs: 22, downMbps: 529 },
  { region: '新加坡 (SG)', rttMs: 46, downMbps: 387 },
  { region: '日本 (JP)', rttMs: 57, downMbps: 135 },
  { region: '台湾 (TW)', rttMs: 41, downMbps: 114 },
  { region: '美国 (US)', rttMs: 143, downMbps: 18 },
];

const monthlyPlansBar = computed(() => {
  const list = brandPlans.value.filter((p) => p.billingCycle === 'monthly' && p.price !== null && p.price <= 200);
  const maxP = Math.max(...list.map((x) => x.price || 0), 1);
  return list.map((p) => ({
    name: p.name,
    price: p.price || 0,
    trafficGB: p.trafficGB,
    pct: Math.round(((p.price || 0) / maxP) * 100),
  }));
});
</script>

<template>
  <section class="zf-obs-panel" aria-label="Dark Network Observatory 数据研究面板">
    <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-bottom:14px;">
      <div>
        <div style="font-size:11.5px;letter-spacing:0.08em;color:var(--zf-obs-muted);font-weight:700;">
          DARK NETWORK OBSERVATORY · 参数与证据观测面板
        </div>
        <h3 style="margin:4px 0 0;font-size:18px;color:var(--zf-obs-text);">
          <template v-if="mode === 'network-topology'">通用代理网络接入原理示意（非品牌物理拓扑）</template>
          <template v-else-if="mode === 'gsy-text-history'">光速云 2026-10-19 非晚高峰历史文字记录（无原图）</template>
          <template v-else>{{ brand.name }} · 基础设施参数与事实覆盖快照</template>
        </h3>
      </div>
      <span style="font-size:11.5px;color:var(--zf-obs-unknown);opacity:0.75;">
        找机场 ZhaoJichang · jichangz.homes
      </span>
    </div>

    <div v-if="mode === 'network-topology'">
      <div class="zf-obs-subpanel">
        <svg viewBox="0 0 760 170" width="760" height="170" style="width:100%;height:auto;" role="img" aria-label="通用代理连接原理示意图">
          <rect x="16" y="42" width="128" height="62" rx="10" fill="#1E2B40" stroke="#8CA9D6" stroke-width="1.5" />
          <text x="80" y="70" text-anchor="middle" fill="#F1F5F9" font-size="13" font-weight="700">用户终端设备</text>
          <text x="80" y="90" text-anchor="middle" fill="#B3C0D1" font-size="11">系统代理 / TUN</text>

          <line x1="144" y1="73" x2="196" y2="73" stroke="#8CA9D6" stroke-width="2" />
          <rect x="196" y="42" width="144" height="62" rx="10" fill="#1E2B40" stroke="#E7B96B" stroke-width="1.5" />
          <text x="268" y="70" text-anchor="middle" fill="#F1F5F9" font-size="13" font-weight="700">入口调度 / 中转</text>
          <text x="268" y="90" text-anchor="middle" fill="#E7B96B" font-size="11">BGP 或直连入口</text>

          <line x1="340" y1="73" x2="394" y2="73" stroke="#54C6A0" stroke-width="2.5" stroke-dasharray="6 4" />
          <rect x="394" y="42" width="150" height="62" rx="10" fill="#1E2B40" stroke="#54C6A0" stroke-width="1.5" />
          <text x="469" y="70" text-anchor="middle" fill="#F1F5F9" font-size="13" font-weight="700">传输链路（依套餐）</text>
          <text x="469" y="90" text-anchor="middle" fill="#54C6A0" font-size="11">IEPL/IPLC 专线或公网</text>

          <line x1="544" y1="73" x2="594" y2="73" stroke="#8CA9D6" stroke-width="2" />
          <rect x="594" y="42" width="150" height="62" rx="10" fill="#1E2B40" stroke="#8CA9D6" stroke-width="1.5" />
          <text x="669" y="70" text-anchor="middle" fill="#F1F5F9" font-size="13" font-weight="700">境外落地与目标</text>
          <text x="669" y="90" text-anchor="middle" fill="#B3C0D1" font-size="11">IP 属性决定风控评分</text>

          <text x="16" y="145" fill="#A0AABC" font-size="11">
            图例说明：实线 = 常规请求路径示意；虚线 = 依赖具体品牌与套餐的跨境传输机制（未核实物理路径）。
          </text>
        </svg>
      </div>
      <p style="margin:10px 0 0;font-size:12.5px;color:var(--zf-obs-muted);">
        限制说明：此图仅为通用网络技术原理示意，不代表任何机场品牌的真实物理拓扑、中转城市或运营商关系。
      </p>
    </div>

    <div v-else-if="mode === 'gsy-text-history'">
      <div class="zf-obs-subpanel">
        <div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:12px;">
          <span class="zf-badge zf-badge-warn">来源：user_supplied（历史文字记录）</span>
          <span class="zf-badge zf-badge-unknown">状态：非本站独立实测 · 非晚高峰 · 缺少原图</span>
        </div>
        <div v-for="row in gsyTextMetrics" :key="row.region" style="margin-bottom:10px;">
          <div style="display:flex;justify-content:space-between;font-size:13px;margin-bottom:4px;" class="tabular-nums">
            <span>{{ row.region }}</span>
            <span>延迟 {{ row.rttMs }} ms ｜ 记载速率 {{ row.downMbps }} Mbps</span>
          </div>
          <div style="height:8px;background:var(--zf-obs-grid);border-radius:999px;overflow:hidden;">
            <div
              :style="{ width: `${Math.round((row.downMbps / 529) * 100)}%` }"
              style="height:100%;background:var(--zf-obs-neutral);"
            />
          </div>
        </div>
      </div>
      <p style="margin:10px 0 0;font-size:12.5px;color:var(--zf-obs-muted);">
        零基线条形图仅按 V2.2 第 212 行历史文字记录等比例渲染，不能替代 2026-08-11 原始测速截图，也不证明长期稳定性或当前晚高峰速率。
      </p>
    </div>

    <div v-else>
      <div class="zf-obs-kpis tabular-nums">
        <div class="zf-obs-subpanel">
          <div style="font-size:12px;color:var(--zf-obs-muted);">收录套餐档数</div>
          <div style="font-size:24px;font-weight:800;color:var(--zf-obs-text);margin-top:4px;">{{ brandPlans.length }} 档</div>
        </div>
        <div class="zf-obs-subpanel">
          <div style="font-size:12px;color:var(--zf-obs-muted);">协议与线路记录</div>
          <div style="font-size:15px;font-weight:700;color:var(--zf-obs-ok);margin-top:6px;">
            {{ [...brand.routes, ...brand.protocols].join(' · ') || '未注明' }}
          </div>
        </div>
        <div class="zf-obs-subpanel">
          <div style="font-size:12px;color:var(--zf-obs-muted);">归档原始截图</div>
          <div style="font-size:24px;font-weight:800;color:var(--zf-obs-warn);margin-top:4px;">{{ brandEvidence.length }} 张</div>
        </div>
        <div class="zf-obs-subpanel">
          <div style="font-size:12px;color:var(--zf-obs-muted);">GEO 事实条目</div>
          <div style="font-size:24px;font-weight:800;color:var(--zf-obs-neutral);margin-top:4px;">{{ brandFactsCount }} 条</div>
        </div>
      </div>

      <div v-if="monthlyPlansBar.length" class="zf-obs-subpanel" style="margin-top:14px;">
        <div style="font-size:13px;font-weight:700;margin-bottom:10px;">常规月付套餐（≤¥200）价格梯度（零基线）</div>
        <div v-for="item in monthlyPlansBar" :key="item.name" style="margin-bottom:8px;">
          <div style="display:flex;justify-content:space-between;font-size:12.5px;margin-bottom:3px;" class="tabular-nums">
            <span>{{ item.name }}</span>
            <span>¥{{ item.price }}/月{{ item.trafficGB ? ` · ${item.trafficGB}GB` : '' }}</span>
          </div>
          <div style="height:7px;background:var(--zf-obs-grid);border-radius:999px;overflow:hidden;">
            <div :style="{ width: `${item.pct}%` }" style="height:100%;background:var(--zf-accent);" />
          </div>
        </div>
      </div>
    </div>
  </section>
</template>

<style scoped>
.zf-obs-kpis {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
}

@media (max-width: 768px) {
  .zf-obs-kpis {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
</style>
