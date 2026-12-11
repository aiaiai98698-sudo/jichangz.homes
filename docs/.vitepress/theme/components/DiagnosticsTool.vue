<script setup lang="ts">
import { computed, ref } from 'vue';

interface IssueRule {
  id: string;
  domain: 'network' | 'short-drama';
  title: string;
  directAnswer: string;
  causes: string[];
  checks: string[];
  riskWarning: string;
}

const rules: IssueRule[] = [
  {
    id: 'node-timeout',
    domain: 'network',
    title: '节点全部超时 / 延迟显示 -1 或 Timeout',
    directAnswer: '先核对系统时间误差与套餐是否到期/流量耗尽，再排查本地网络拦截与订阅地址是否已更新。单次节点超时不能直接推断机场跑路。',
    causes: ['本机系统时间与标准时间偏差超过 60 秒（影响 TLS/Trojan/VMess 握手）', '套餐到期或当月流量耗尽', '节点域名已变更但客户端未拉取新订阅'],
    checks: ['核对电脑/手机开启自动同步网络时间', '登录官网面板查看剩余流量与到期状态', '测试单节点切换直连/不同运营商网络（Wi-Fi 与蜂窝对照）'],
    riskWarning: '不要在未知原因前频繁删除重装或购买重复套餐。',
  },
  {
    id: 'sub-fail',
    domain: 'network',
    title: '订阅导入或更新失败（YAML / 格式错误）',
    directAnswer: '订阅失败通常源于客户端与订阅格式不匹配（如旧 Clash Premium 导入含 VLESS 的 Mihomo 配置），或拉取订阅时本身处于代理阻断状态。',
    causes: ['客户端内核不支持该协议（如原版 Clash 不支持 VLESS / Hysteria 2）', '机场仅限专属客户端而禁用了第三方订阅', '国内网络环境下直连拉取订阅域名超时'],
    checks: ['确认客户端内核是否为 Mihomo 或 sing-box', '在品牌档案页核实是否支持第三方订阅与适用套餐', '临时关闭旧代理后重新更新订阅，或使用合规官网新链接'],
    riskWarning: '严禁把私人订阅链接粘贴到来源不明的第三方在线转换网站。',
  },
  {
    id: 'tun-dns',
    domain: 'network',
    title: '开启系统代理或 TUN 后网页无法打开 / DNS 异常',
    directAnswer: '多由残留代理端口未清理、TUN 与企业 VPN/杀毒软件虚拟网卡冲突，或 Fake-IP 缓存未刷新导致。',
    causes: ['同时开启了系统代理与另一个 VPN/加速器客户端', '未以管理员/Root 权限创建 TUN 虚拟网卡', '系统遗留旧版客户端的静态代理设置'],
    checks: ['先关闭 TUN 与系统代理，确认原生宽带本身可访问国内网页', '确保同一时间只运行一个代理客户端', '切换内核 DNS 模式或刷新本地 DNS 缓存，保留可回退记录'],
    riskWarning: '修改系统网络配置前记录原 DNS 设置，确保可随时恢复。',
  },
  {
    id: 'ai-region',
    domain: 'network',
    title: 'AI 工具网页/APP 提示地区不可用或风控拦截',
    directAnswer: '节点可连通不等于平台账户通过地区与风控审核。不同机场节点出口 IP（如香港/机房 IP）常被 OpenAI / Gemini 限制，需分别核查服务条款与节点地区。',
    causes: ['使用香港节点访问不支持香港地区的 AI 服务（如部分服务仅APP或失败）', '共享机房 IP 触发频繁验证', '浏览器缓存了原先受限地区的 Cookie 或账户所属区域不符'],
    checks: ['查阅 AI 官方支持国家/地区列表', '切勿混用高风险共享号或违规绕过验证', '对照品牌页面历史截图中的节点地区标注（例如 2026-08-19 图中香港节点对 OpenAI/Gemini 的差异）'],
    riskWarning: '购买任何机场套餐前，不应假定其所有节点均永久解锁特定 AI 应用。',
  },
  {
    id: 'sd-drift',
    domain: 'short-drama',
    title: 'AI 短剧角色换脸、服装漂移或背景跳变',
    directAnswer: '多因参考素材锚点不足、单镜头动作过长或缺少空间布局约束，不能仅靠固定随机种子解决。',
    causes: ['未建立正面/侧面/全身三视图角色卡', '提示词中同时描述过多复杂动作切换', '跨场次缺少固定场景光影与门窗方位设定'],
    checks: ['回到角色设定表锁定发色、服饰与道具关键词', '将长动作拆分为 3–5 秒单动作短镜', '在分镜之间插入局部重绘或过渡空镜保持视线轴线'],
    riskWarning: '废片较多时先用静态预演校验节奏，避免盲目连点生成浪费积分。',
  },
  {
    id: 'sd-gen-fail',
    domain: 'short-drama',
    title: 'AI 视频生成任务失败、口型不同步或字幕报错',
    directAnswer: '任务失败未必是网络问题，常见于输入格式、并发额度、内容安全策略拦截或音频时长与镜头帧率不匹配。',
    causes: ['输入参考图触及人物肖像/版权安全校验', '音频超长或未对齐片段帧率导致口型漂移', '账户并发任务数达上限或剩余积分不足'],
    checks: ['先核对官方服务状态页面与账户剩余额度', '确认参考图像均为原创或已获明确授权素材', '人工校对字幕断句、人名专有名词及竖屏安全区'],
    riskWarning: '不要重复盲目提交失败任务以免重复扣费。',
  },
];

const selectedId = ref<string>('node-timeout');
const currentRule = computed(() => rules.find((r) => r.id === selectedId.value) || rules[0]);
</script>

<template>
  <section class="zf-card" aria-labelledby="diag-heading">
    <span class="zf-badge zf-badge-primary">规则式故障诊断助手（不采集设备数据 · 不修改系统配置）</span>
    <h2 id="diag-heading" style="margin:8px 0 6px;font-size:20px;">选择您遇到的具体异常现象</h2>
    <p style="margin:0 0 14px;font-size:13px;color:var(--zf-muted);">
      按照“直接回答 → 可能原因 → 合理检查顺序 → 可逆恢复提示”逐项排查，不冒充实时设备监控。
    </p>

    <div style="display:flex;flex-wrap:wrap;gap:8px;margin-bottom:16px;">
      <button
        v-for="r in rules"
        :key="r.id"
        type="button"
        class="zf-btn"
        :class="{ 'zf-btn-primary': selectedId === r.id }"
        style="font-size:13px;"
        @click="selectedId = r.id"
      >
        {{ r.domain === 'network' ? '网络｜' : '短剧｜' }}{{ r.title.split(' / ')[0] }}
      </button>
    </div>

    <div class="zf-card" style="background:var(--zf-bg);padding:18px;">
      <h3 style="margin:0 0 8px;font-size:18px;color:var(--zf-primary);">{{ currentRule.title }}</h3>
      <p style="margin:0 0 12px;font-size:14px;line-height:1.65;">
        <strong>直接排查结论：</strong>{{ currentRule.directAnswer }}
      </p>
      <div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:14px;font-size:13.5px;">
        <div>
          <strong>常见原因：</strong>
          <ul style="margin:6px 0 0;padding-left:18px;line-height:1.65;">
            <li v-for="c in currentRule.causes" :key="c">{{ c }}</li>
          </ul>
        </div>
        <div>
          <strong>建议检查顺序（可逆操作）：</strong>
          <ol style="margin:6px 0 0;padding-left:18px;line-height:1.65;">
            <li v-for="ck in currentRule.checks" :key="ck">{{ ck }}</li>
          </ol>
        </div>
      </div>
      <div style="margin-top:12px;padding:10px 12px;border-radius:8px;background:var(--zf-warn-bg);color:var(--zf-warn-text);font-size:13px;">
        <strong>风险提示：</strong>{{ currentRule.riskWarning }}
      </div>
    </div>
  </section>
</template>
