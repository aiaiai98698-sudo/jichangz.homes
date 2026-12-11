<script setup lang="ts">
import { computed, ref } from 'vue';
import { shortDramaTools, shortDramaWorkflows } from '../utils/catalog';

const props = withDefaults(
  defineProps<{
    categoryFilterDefault?: string;
    showWorkflow?: boolean;
    showTemplates?: boolean;
  }>(),
  { categoryFilterDefault: 'all', showWorkflow: true, showTemplates: false }
);

const categoryFilter = ref<string>(props.categoryFilterDefault);
const activeStep = ref<number>(1);
const copiedTpl = ref<string>('');

const categories = [
  'all',
  '剧本策划与故事开发',
  '角色设计与分镜图像',
  '视频生成模型与创作平台',
  '一站式创作与短剧工作室',
  '配音、音乐与音频制作',
  '剪辑、字幕与画质交付',
];

const filteredTools = computed(() => {
  if (categoryFilter.value === 'all') return shortDramaTools;
  return shortDramaTools.filter((t) => t.category === categoryFilter.value);
});

const currentWorkflow = computed(
  () => shortDramaWorkflows.find((w) => w.step === activeStep.value) || shortDramaWorkflows[0]
);

const templates = [
  {
    id: 'character-card',
    title: '原创角色设定表模板 (CH01)',
    body: `characterId: CH01_v01
角色名/定位: 【虚构角色名 / 主角】
年龄与外貌锚点: 【年龄段、脸型、发色、发型长度、五官特征】
固定服饰与道具: 【主色调外套、随身标志性道具】
允许变化范围: 【仅允许切换外景光影，禁止变更发色与主道具】
参考素材与授权状态: 【自有草图/授权参考图编号 + consentId】
连续性备注: 【左颊/右肩特征、身高与对手戏角色相对比例】`,
  },
  {
    id: 'storyboard-row',
    title: '分镜与生成台账模板 (SC_SH)',
    body: `shotId: SD01_E01_SC01_SH001
叙事目的: 【本镜头推动的冲突或信息】
景别/机位/运镜: 【中景 / 平视 / 缓慢推进】
起止状态与动作: 【角色从门口走进并合上笔记本】
参考素材ID: 【CH01_v01 + SC01_BG_v01】
实际使用工具与版本: 【工具名 + 模型版本 + 分辨率 + 时长】
生成次数 / 有效输出 / 废片原因: 【第2次通过 / 第1次手部变形】
权利核查状态: 【原创剧本 + 授权音色 + AI标识待加】`,
  },
];

async function copyTpl(id: string, body: string) {
  try {
    await navigator.clipboard.writeText(body);
    copiedTpl.value = id;
    setTimeout(() => (copiedTpl.value = ''), 2000);
  } catch {
    copiedTpl.value = '';
  }
}
</script>

<template>
  <div class="zf-sd-hub">
    <section v-if="showWorkflow" class="zf-card" style="margin-bottom:20px;">
      <span class="zf-badge zf-badge-gold">Z-Creator · 九步交互式制作流程导航（方法指南 · 非在线生成工具）</span>
      <h2 style="margin:8px 0 12px;font-size:20px;">AI 短剧与漫剧九步制作工作流</h2>
      <div style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:14px;">
        <button
          v-for="wf in shortDramaWorkflows"
          :key="wf.step"
          type="button"
          class="zf-btn"
          :class="{ 'zf-btn-primary': activeStep === wf.step }"
          style="padding:6px 10px;font-size:12.5px;"
          @click="activeStep = wf.step"
        >
          {{ wf.code }}. {{ wf.title }}
        </button>
      </div>

      <div class="zf-card" style="background:var(--zf-bg);padding:16px;">
        <h3 style="margin:0 0 6px;font-size:17px;color:var(--zf-primary);">
          步骤 {{ currentWorkflow.code }}：{{ currentWorkflow.title }}
        </h3>
        <p style="margin:0 0 10px;font-size:13.5px;line-height:1.65;">{{ currentWorkflow.summary }}</p>
        <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:12px;font-size:13px;">
          <div>
            <strong>输入要求：</strong>
            <ul style="margin:4px 0 0;padding-left:18px;">
              <li v-for="i in currentWorkflow.inputs" :key="i">{{ i }}</li>
            </ul>
          </div>
          <div>
            <strong>产出物：</strong>
            <ul style="margin:4px 0 0;padding-left:18px;">
              <li v-for="o in currentWorkflow.outputs" :key="o">{{ o }}</li>
            </ul>
          </div>
          <div>
            <strong>人工审核与失败处理：</strong>
            <p style="margin:4px 0 0;color:var(--zf-muted);">{{ currentWorkflow.humanCheck }}</p>
            <p style="margin:4px 0 0;color:var(--zf-warn-text);">{{ currentWorkflow.failureHandling }}</p>
          </div>
        </div>
      </div>
    </section>

    <section class="zf-card" style="margin-bottom:20px;">
      <div style="display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-bottom:12px;">
        <div>
          <h2 style="margin:0 0 4px;font-size:20px;">AI 短剧制作工具数据库（{{ filteredTools.length }}/{{ shortDramaTools.length }} 份）</h2>
          <p style="margin:0;font-size:13px;color:var(--zf-muted);">
            区分工作室、底层模型与传统后期软件（即梦 ≠ Seedance，Flow ≠ Veo，剪映 ≠ CapCut）；跨库同实体复用主链接。
          </p>
        </div>
        <a href="/ai/short-drama/cost/" class="zf-btn zf-btn-primary">打开短剧预算计算器 →</a>
      </div>

      <div v-if="categoryFilterDefault === 'all'" style="display:flex;flex-wrap:wrap;gap:6px;margin-bottom:14px;">
        <button
          v-for="cat in categories"
          :key="cat"
          type="button"
          class="zf-btn"
          :class="{ 'zf-btn-primary': categoryFilter === cat }"
          style="padding:6px 10px;font-size:12.5px;"
          @click="categoryFilter = cat"
        >
          {{ cat === 'all' ? '全部六大类 (40)' : cat }}
        </button>
      </div>

      <div class="zf-sd-grid">
        <article v-for="t in filteredTools" :key="t.toolId" :id="t.toolId" class="zf-card" style="padding:15px;display:flex;flex-direction:column;">
          <div style="display:flex;flex-wrap:wrap;gap:5px;margin-bottom:8px;">
            <span class="zf-badge zf-badge-primary">{{ t.productType }}</span>
            <span class="zf-badge" :class="t.sourceStatus === 'official_body' ? 'zf-badge-ok' : 'zf-badge-warn'">
              {{ t.sourceStatus === 'official_body' ? '官方正文支持' : t.sourceStatus === 'official_entry' ? '入口有限' : '候选待核' }}
            </span>
          </div>
          <h3 style="margin:0 0 6px;font-size:16px;">{{ t.name }}</h3>
          <p style="margin:0 0 6px;font-size:13px;line-height:1.55;">{{ t.shortDramaRole }}</p>
          <p style="margin:0 0 8px;font-size:12px;color:var(--zf-warn-text);">{{ t.limitations }}</p>
          <div style="margin-top:auto;display:flex;flex-wrap:wrap;justify-content:space-between;gap:8px;font-size:12px;">
            <a :href="t.officialUrl" target="_blank" rel="noopener noreferrer">官方入口 ↗</a>
            <a v-if="t.existingEntityId" :href="t.primaryCanonicalUrl">主实体档案 →</a>
            <span v-else style="color:var(--zf-muted);">{{ t.code }} · 未实测</span>
          </div>
        </article>
      </div>
    </section>

    <section v-if="showTemplates" class="zf-card">
      <h2 style="margin:0 0 12px;font-size:19px;">可复制资产治理模板（不上传私人素材）</h2>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:14px;">
        <div v-for="tpl in templates" :key="tpl.id" style="border:1px solid var(--zf-border);border-radius:10px;padding:14px;background:var(--zf-bg);">
          <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
            <strong style="font-size:14px;">{{ tpl.title }}</strong>
            <button type="button" class="zf-btn" style="padding:4px 9px;font-size:12px;" @click="copyTpl(tpl.id, tpl.body)">
              {{ copiedTpl === tpl.id ? '已复制' : '复制模板' }}
            </button>
          </div>
          <pre style="margin:0;white-space:pre-wrap;font-size:12px;line-height:1.55;color:var(--zf-ink);">{{ tpl.body }}</pre>
        </div>
      </div>
    </section>
  </div>
</template>

<style scoped>
.zf-sd-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}

@media (max-width: 720px) {
  .zf-sd-grid {
    grid-template-columns: 1fr;
  }
}
</style>
