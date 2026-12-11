<script setup lang="ts">
import { computed, ref, watch } from 'vue';
import { useData, useRoute } from 'vitepress';
import DefaultTheme from 'vitepress/theme';

const { frontmatter, page } = useData();
const route = useRoute();
const mobileMenuOpen = ref(false);

watch(
  () => route.path,
  () => {
    mobileMenuOpen.value = false;
  }
);

const navGroups = [
  {
    text: '机场推荐',
    link: '/recommend/',
    items: [
      { text: '综合机场推荐', desc: '15家商业推荐与真实决策逻辑', link: '/recommend/' },
      { text: '排行榜口径说明', desc: '商业排序与客观测算边界', link: '/recommend/ranking/' },
      { text: '新手选购指南', desc: '从需求到购买前核查七步法', link: '/recommend/selection-guide/' },
    ],
  },
  {
    text: '找套餐',
    link: '/pricing/',
    items: [
      { text: 'Z-Finder 需求查找', desc: '按周期、预算、流量与系统主动筛选', link: '/find/' },
      { text: '套餐价格总览', desc: '231条原始价格记录口径说明', link: '/pricing/' },
      { text: '年付机场研究', desc: '实际年付总额与折合月价对照', link: '/pricing/yearly/' },
      { text: '不限时流量包', desc: '一次性流量与名义每GB成本', link: '/pricing/one-time/' },
      { text: '价格榜研究口径', desc: '不同周期与历史状态的分隔规则', link: '/pricing/ranking/' },
    ],
  },
  {
    text: '品牌研究',
    link: '/brands/',
    items: [
      { text: 'Z-Atlas 全部34家品牌', desc: '完整收录档案与证据状态索引', link: '/brands/' },
      { text: '光速云旗舰深评', desc: '第一主推 · 七档套餐与证据核查', link: '/brands/guangsuyun/' },
      { text: 'Z-Compare 横向比较', desc: '2–4个品牌/套餐同口径对照', link: '/compare/' },
      { text: '优惠与订阅入口', desc: '全部原始注册入口与佣金披露', link: '/offers/' },
    ],
  },
  {
    text: '使用指南',
    link: '/guides/',
    items: [
      { text: '客户端大全（28款）', desc: 'Windows / Mac / Android / iOS / Linux / OpenWrt', link: '/clients/' },
      { text: 'Clash Verge Rev 教程', desc: 'Mihomo 内核、系统代理与 TUN 区别', link: '/clients/clash-verge-rev/' },
      { text: '客户端兼容性查询', desc: '按系统与协议核查品牌兼容边界', link: '/compatibility/' },
      { text: '网络技术百科', desc: 'IEPL/IPLC、VLESS、Hysteria 2 与 IP 属性', link: '/network/' },
      { text: '故障诊断工具', desc: '节点超时、订阅失败与 TUN 排查', link: '/diagnostics/' },
      { text: '风险情报与避坑', desc: '跑路预警口径、虚假测速与退款核查', link: '/intel/' },
    ],
  },
  {
    text: 'AI与创作',
    link: '/ai/',
    items: [
      { text: '通用 AI 工具库（45款）', desc: '八大分类工具条件、入口与限制', link: '/ai/' },
      { text: 'AI 短剧与漫剧制作', desc: '六类40款工具与九步制作工作流', link: '/ai/short-drama/' },
      { text: 'AI 短剧成本计算器', desc: '按秒/积分/次与返工系数预算', link: '/ai/short-drama/cost/' },
      { text: 'AI 短剧版权与合规', desc: '改编权、肖像音色与平台标识核查', link: '/ai/short-drama/rights/' },
    ],
  },
  {
    text: '免费资源',
    link: '/resources/',
    items: [
      { text: '免费资源中心（48份）', desc: '网络、SEO、建站、设计、办公与开源软件', link: '/resources/' },
    ],
  },
  {
    text: '数据与工具',
    link: '/research/',
    items: [
      { text: 'Z-Receipt 消费成本清单', desc: '计算实际付款、年支出与每GB成本', link: '/tools/cost/' },
      { text: 'Z-Evidence 事实证据中心', desc: '23张原始截图、374条事实与冲突登记', link: '/evidence/' },
      { text: 'Dark Network Observatory', desc: '专业网络数据可视化与参数研究', link: '/lab/' },
      { text: '实用工具合集', desc: '全站筛选、比较、成本与排查入口', link: '/tools/' },
    ],
  },
];

const isHome = computed(() => route.path === '/' || frontmatter.value.layout === 'home');
const isNotFound = computed(() => page.value.isNotFound);

const pagefindCategory = computed(() => {
  const p = route.path;
  if (p.startsWith('/brands/') || p.startsWith('/recommend/') || p.startsWith('/pricing/') || p === '/find/' || p === '/compare/' || p === '/offers/') {
    return 'brand';
  }
  if (p.startsWith('/clients/') || p.startsWith('/compatibility/')) return 'client';
  if (p.startsWith('/ai/short-drama/')) return 'short-drama';
  if (p.startsWith('/ai/')) return 'ai';
  if (p.startsWith('/resources/')) return 'resource';
  return 'network';
});

const breadcrumbs = computed(() => {
  if (isHome.value || isNotFound.value) return [];
  const segs = route.path.split('/').filter(Boolean);
  const labelMap: Record<string, string> = {
    recommend: '机场推荐',
    ranking: '排行榜与口径',
    'selection-guide': '选购指南',
    pricing: '套餐与价格',
    yearly: '年付机场',
    'one-time': '不限时套餐',
    find: 'Z-Finder 需求查找',
    compare: 'Z-Compare 横向比较',
    brands: '品牌研究 Z-Atlas',
    guides: '使用指南',
    clients: '客户端大全',
    'clash-verge-rev': 'Clash Verge Rev',
    compatibility: '客户端兼容查询',
    network: '网络技术百科',
    'iepl-iplc': 'IEPL 与 IPLC 区别',
    diagnostics: '故障诊断',
    intel: '风险情报',
    ai: 'AI 工具库',
    'short-drama': 'AI 短剧与漫剧',
    script: '剧本策划',
    image: '角色与分镜',
    video: '视频生成',
    studio: '短剧工作室',
    audio: '配音与音频',
    editing: '剪辑与交付',
    workflow: '制作全流程',
    cost: '成本与预算',
    rights: '版权与合规',
    troubleshooting: '短剧故障排查',
    resources: '免费资源中心',
    research: '数据与工具',
    tools: '实用计算工具',
    evidence: '事实证据中心',
    lab: '观测台实验室',
    offers: '优惠与订阅入口',
    scenarios: '使用场景',
    search: '全站搜索',
    about: '关于找机场',
    methodology: '研究方法',
    'editorial-policy': '编辑原则',
    disclosure: '商业推广说明',
    privacy: '隐私政策',
    terms: '服务条款',
    disclaimer: '免责声明',
    contact: '联系方式',
    corrections: '内容纠错',
    changelog: '更新记录',
    sitemap: 'HTML 网站地图',
  };

  const items: Array<{ label: string; link: string }> = [{ label: '首页', link: '/' }];
  let acc = '';
  segs.forEach((seg, idx) => {
    acc += `/${seg}`;
    const isLast = idx === segs.length - 1;
    const label = isLast && page.value.title ? page.value.title.split('｜')[0] : labelMap[seg] || seg;
    items.push({ label, link: `${acc}/` });
  });
  return items;
});
</script>

<template>
  <div class="zf-shell">
    <div class="zf-dev-ribbon">
      找机场 ZhaoJichang（<code>jichangz.homes</code>）｜价格与在售状态以官网实时核验为准｜<a href="/disclosure/">商业披露</a>
    </div>

    <header class="zf-header-bar">
      <div class="zf-header-inner">
        <a href="/" class="zf-brand-link" aria-label="找机场 ZhaoJichang 首页">
          <img src="/images/logo.svg" alt="找机场 ZhaoJichang" width="188" height="38" style="height:38px;width:auto;" />
        </a>

        <nav aria-label="主导航">
          <ul class="zf-nav-list">
            <li v-for="group in navGroups" :key="group.link" class="zf-nav-item">
              <a
                :href="group.link"
                class="zf-nav-link"
                :class="{ 'is-active': route.path.startsWith(group.link) }"
              >
                {{ group.text }}
              </a>
              <div class="zf-mega-menu">
                <a v-for="item in group.items" :key="item.link" :href="item.link" class="zf-mega-link">
                  {{ item.text }}
                  <span>{{ item.desc }}</span>
                </a>
              </div>
            </li>
          </ul>
        </nav>

        <div class="zf-header-actions">
          <a href="/search/" class="zf-btn" aria-label="站内搜索">
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2" aria-hidden="true">
              <circle cx="11" cy="11" r="7" />
              <path d="M20 20L16.2 16.2" />
            </svg>
            <span class="zf-search-text">搜索</span>
          </a>
          <a href="/find/" class="zf-btn zf-btn-primary">需求查找</a>
          <button
            type="button"
            class="zf-mobile-toggle"
            :aria-expanded="mobileMenuOpen"
            aria-label="展开或收起导航菜单"
            @click="mobileMenuOpen = !mobileMenuOpen"
          >
            {{ mobileMenuOpen ? '关闭' : '菜单' }}
          </button>
        </div>
      </div>

      <div v-if="mobileMenuOpen" class="zf-mobile-drawer">
        <div v-for="group in navGroups" :key="group.link" style="margin-bottom:14px;">
          <a :href="group.link" style="font-weight:700;color:var(--zf-primary);text-decoration:none;display:block;margin-bottom:6px;">
            {{ group.text }}
          </a>
          <div style="display:flex;flex-wrap:wrap;gap:6px 12px;">
            <a
              v-for="item in group.items"
              :key="item.link"
              :href="item.link"
              style="font-size:13px;color:var(--zf-muted);text-decoration:none;"
            >
              {{ item.text }}
            </a>
          </div>
        </div>
      </div>
    </header>

    <main
      id="main-content"
      :data-pagefind-body="!isNotFound && route.path !== '/search/' ? '' : null"
    >
      <span
        v-if="!isNotFound && route.path !== '/search/'"
        :data-pagefind-filter="`category:${pagefindCategory}`"
        style="display:none;"
      />
      <div v-if="isNotFound" style="max-width:760px;margin:64px auto;padding:0 20px;">
        <div class="zf-card">
          <span class="zf-badge zf-badge-warn">HTTP 404 · 页面不存在</span>
          <h1 style="margin:14px 0 8px;font-size:28px;">未找到您访问的页面</h1>
          <p style="color:var(--zf-muted);line-height:1.7;">
            该路径可能尚未建立或已合并至规范页面。您可以通过需求查找工作台、全站搜索或网站地图继续查找。
          </p>
          <div style="display:flex;flex-wrap:wrap;gap:10px;margin-top:18px;">
            <a href="/" class="zf-btn zf-btn-primary">返回首页</a>
            <a href="/find/" class="zf-btn">Z-Finder 需求查找</a>
            <a href="/search/" class="zf-btn">站内搜索</a>
            <a href="/sitemap/" class="zf-btn">HTML 网站地图</a>
          </div>
        </div>
      </div>

      <div v-else-if="isHome" class="zf-home-wrap">
        <Content />
      </div>

      <div v-else class="zf-doc-container">
        <nav v-if="breadcrumbs.length" aria-label="面包屑导航" class="zf-breadcrumb">
          <template v-for="(bc, idx) in breadcrumbs" :key="bc.link">
            <span v-if="idx > 0" aria-hidden="true" style="margin:0 6px;color:var(--zf-border-strong);">/</span>
            <a v-if="idx < breadcrumbs.length - 1" :href="bc.link">{{ bc.label }}</a>
            <span v-else aria-current="page" style="color:var(--zf-ink);font-weight:600;">{{ bc.label }}</span>
          </template>
        </nav>
        <div class="vp-doc zf-doc-article">
          <Content />
        </div>
      </div>
    </main>

    <footer class="zf-footer">
      <div class="zf-footer-inner">
        <div class="zf-footer-grid">
          <div>
            <img src="/images/logo-horizontal.svg" alt="找机场 ZhaoJichang" width="220" height="41" style="height:41px;width:auto;" />
            <p style="margin:12px 0 8px;font-weight:700;color:var(--zf-ink);">找机场，不靠猜 · Zero Guesswork Editorial</p>
            <p style="margin:0 0 12px;font-size:13.5px;color:var(--zf-muted);line-height:1.65;">
              中文机场发现与消费决策门户。围绕真实付款金额、流量周期、客户端兼容性与可追溯事实证据构建研究档案，不虚构评分与自动化排名。
            </p>
            <div style="font-size:13px;color:var(--zf-muted);">
              Telegram 联系：
              <a href="https://t.me/XXFF555333" target="_blank" rel="noopener noreferrer" style="color:var(--zf-primary);font-weight:600;">
                @XXFF555333
              </a>
            </div>
          </div>

          <div>
            <h3 class="zf-footer-title">核心导航</h3>
            <ul class="zf-footer-links">
              <li><a href="/recommend/">机场推荐</a></li>
              <li><a href="/brands/">品牌研究</a></li>
              <li><a href="/pricing/">套餐价格</a></li>
              <li><a href="/find/">需求查找</a></li>
              <li><a href="/clients/">客户端</a></li>
              <li><a href="/ai/">AI 工具</a></li>
              <li><a href="/ai/short-drama/">AI 短剧</a></li>
              <li><a href="/resources/">免费资源</a></li>
            </ul>
          </div>

          <div>
            <h3 class="zf-footer-title">知识与服务</h3>
            <ul class="zf-footer-links">
              <li><a href="/methodology/">研究方法</a></li>
              <li><a href="/evidence/">事实证据</a></li>
              <li><a href="/editorial-policy/">编辑原则</a></li>
              <li><a href="/disclosure/">商业推广说明</a></li>
              <li><a href="/intel/">风险知识</a></li>
              <li><a href="/contact/">联系方式</a></li>
              <li><a href="/corrections/">内容纠错</a></li>
              <li><a href="/tools/cost/">消费成本清单</a></li>
            </ul>
          </div>
        </div>

        <div class="zf-footer-bottom">
          <div>© 2026 找机场 ZhaoJichang（jichangz.homes）· 商业推荐含推广链接，实际价格与服务条件以各提供方为准。</div>
          <nav class="zf-footer-trust-links" aria-label="底部规范导航">
            <a href="/about/">关于我们</a>
            <span aria-hidden="true">｜</span>
            <a href="/privacy/">隐私政策</a>
            <span aria-hidden="true">｜</span>
            <a href="/terms/">服务条款</a>
            <span aria-hidden="true">｜</span>
            <a href="/disclaimer/">免责声明</a>
            <span aria-hidden="true">｜</span>
            <a href="/corrections/">内容纠错</a>
            <span aria-hidden="true">｜</span>
            <a href="/changelog/">更新记录</a>
            <span aria-hidden="true">｜</span>
            <a href="/sitemap/">Sitemap</a>
          </nav>
        </div>
      </div>
    </footer>
  </div>
</template>

<style scoped>
.zf-home-wrap {
  max-width: 1360px;
  margin: 0 auto;
  padding: 28px 20px 12px;
}

.zf-doc-container {
  max-width: 1120px;
  margin: 0 auto;
  padding: 24px 20px 40px;
}

.zf-breadcrumb {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  font-size: 13px;
  color: var(--zf-muted);
  margin-bottom: 18px;
}

.zf-breadcrumb a {
  color: var(--zf-muted);
  text-decoration: none;
}

.zf-breadcrumb a:hover {
  color: var(--zf-primary);
  text-decoration: underline;
}

@media (max-width: 460px) {
  .zf-search-text {
    display: none;
  }
}
</style>
