<script setup lang="ts">
import { computed, ref } from 'vue';
import { clients, brands } from '../utils/catalog';

const platformFilter = ref<string>('all');
const query = ref<string>('');
const platforms = ['all', 'Windows', 'macOS', 'Android', 'iOS/iPadOS', 'Linux', 'OpenWrt'];

const filteredClients = computed(() => {
  const q = query.value.trim().toLowerCase();
  return clients.filter((c) => {
    if (platformFilter.value !== 'all' && !c.platforms.includes(platformFilter.value)) return false;
    if (!q) return true;
    return (
      c.name.toLowerCase().includes(q) ||
      c.cores.join(' ').toLowerCase().includes(q) ||
      c.researchFocus.toLowerCase().includes(q) ||
      c.facts.toLowerCase().includes(q)
    );
  });
});

// Interactive compatibility checker
const selectedBrandId = ref<string>('guangsuyun');
const selectedPlatform = ref<string>('Windows');

const compatResult = computed(() => {
  const brand = brands.find((b) => b.brandId === selectedBrandId.value);
  if (!brand) return { brand: null, matchingClients: [], note: '' };
  const platClients = clients.filter((c) => c.platforms.includes(selectedPlatform.value));
  const txt = brand.clientSummary + ' ' + brand.rawArchiveSection;
  const matchingClients = platClients.map((c) => {
    const mentioned = txt.toLowerCase().includes(c.name.toLowerCase()) ||
      (c.name.includes('Clash') && txt.includes('Clash')) ||
      (c.name === 'Shadowrocket' && txt.includes('Shadowrocket'));
    let status = '未知（不可推断兼容）';
    if (brand.clientSummary.includes('仅') && brand.hasCustomClient && !brand.supportsThirdPartySub) {
      status = '需核对：品牌资料倾向专属客户端或有限第三方支持';
    } else if (mentioned) {
      status = '资料提及相关兼容（具体版本与套餐限额需核对）';
    } else if (brand.supportsThirdPartySub) {
      status = '品牌提及第三方订阅支持，但未单独列出该软件版本';
    }
    return { client: c, status };
  });
  return { brand, matchingClients };
});
</script>

<template>
  <section>
    <div class="zf-card" style="margin-bottom:20px;">
      <span class="zf-badge zf-badge-primary">客户端与品牌兼容查询工具</span>
      <h2 style="margin:8px 0 6px;font-size:19px;">按品牌与操作系统核对客户端条件</h2>
      <p style="margin:0 0 12px;font-size:13px;color:var(--zf-muted);">
        严格区分客户端、内核、协议与机场服务；资料未明确列出的软件保持“未知”，绝不将未知等价为不支持或全部兼容。
      </p>
      <div style="display:flex;flex-wrap:wrap;gap:10px;margin-bottom:14px;">
        <select v-model="selectedBrandId" aria-label="选择机场品牌" style="padding:8px 10px;border:1px solid var(--zf-border);border-radius:8px;font-size:13.5px;">
          <option v-for="b in brands" :key="b.brandId" :value="b.brandId">
            #{{ b.displayOrder }} {{ b.name }}
          </option>
        </select>
        <select v-model="selectedPlatform" aria-label="选择操作系统" style="padding:8px 10px;border:1px solid var(--zf-border);border-radius:8px;font-size:13.5px;">
          <option v-for="p in platforms.slice(1)" :key="p" :value="p">{{ p }}</option>
        </select>
      </div>
      <div v-if="compatResult.brand" style="font-size:13px;margin-bottom:10px;padding:10px 12px;background:var(--zf-mist);border-radius:8px;">
        <strong>{{ compatResult.brand.name }} 客户端与订阅摘要：</strong>{{ compatResult.brand.clientSummary || '资料未提供完整列表' }}
      </div>
      <div class="zf-table-wrap">
        <table class="zf-table">
          <thead>
            <tr>
              <th>客户端</th>
              <th>内核参考</th>
              <th>当前品牌资料状态 ({{ selectedPlatform }})</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="row in compatResult.matchingClients" :key="row.client.clientId">
              <td>
                <a :href="`#${row.client.clientId}`" style="font-weight:700;">{{ row.client.name }}</a>
              </td>
              <td>{{ row.client.cores.join(' / ') || '以官方文档为准' }}</td>
              <td style="font-size:12.5px;">{{ row.status }}</td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <div class="zf-card" style="margin-bottom:16px;">
      <h2 style="margin:0 0 10px;font-size:19px;">全部 28 款代理客户端档案总表</h2>
      <div style="display:flex;flex-wrap:wrap;gap:10px;align-items:center;">
        <input
          v-model="query"
          type="search"
          placeholder="检索客户端名、内核 (Mihomo/sing-box/Xray) 或特性..."
          aria-label="检索客户端"
          style="flex:1;min-width:210px;padding:8px 12px;border:1px solid var(--zf-border);border-radius:8px;font-size:13.5px;"
        />
        <div style="display:flex;flex-wrap:wrap;gap:6px;">
          <button
            v-for="p in platforms"
            :key="p"
            type="button"
            class="zf-btn"
            :class="{ 'zf-btn-primary': platformFilter === p }"
            @click="platformFilter = p"
          >
            {{ p === 'all' ? '全部平台 (28)' : p }}
          </button>
        </div>
      </div>
    </div>

    <div class="zf-clients-grid">
      <article v-for="c in filteredClients" :key="c.clientId" :id="c.clientId" class="zf-card" style="padding:16px;">
        <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:8px;">
          <span v-for="p in c.platforms" :key="p" class="zf-badge zf-badge-primary">{{ p }}</span>
          <span v-for="core in c.cores" :key="core" class="zf-badge zf-badge-gold">{{ core }}</span>
        </div>
        <h3 style="margin:0 0 6px;font-size:17px;">{{ c.name }}</h3>
        <p style="margin:0 0 6px;font-size:12.5px;color:var(--zf-primary);font-weight:600;">研究主轴：{{ c.researchFocus }}</p>
        <p style="margin:0 0 8px;font-size:13px;color:var(--zf-muted);line-height:1.6;">{{ c.facts }}</p>
        <div style="font-size:12px;color:var(--zf-muted);display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;margin-top:8px;">
          <a :href="c.officialUrl" target="_blank" rel="noopener noreferrer">官方项目/商店入口 ↗</a>
          <a v-if="c.clientId === 'clash-verge-rev'" href="/clients/clash-verge-rev/" style="font-weight:700;">专题详解 →</a>
        </div>
      </article>
    </div>
  </section>
</template>

<style scoped>
.zf-clients-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
}

@media (max-width: 760px) {
  .zf-clients-grid {
    grid-template-columns: 1fr;
  }
}
</style>
