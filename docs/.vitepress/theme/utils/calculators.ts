/**
 * Pure financial and budgeting calculations for Z-Receipt & AI Short Drama Cost Calculator.
 * Shared by Vue components and Node automated unit tests.
 */

export interface ReceiptInput {
  billingCycle: 'monthly' | 'quarterly' | 'semi-annual' | 'yearly' | 'biennial' | 'triennial' | 'one-time' | 'free' | 'unknown';
  actualPayment: number | null;
  trafficGB: number | null;
  trafficResetPeriod: 'monthly' | 'daily' | 'annual-pool' | 'one-time' | 'unknown';
  expectedMonthlyUsageGB: number | null;
  discountRate?: number | null; // e.g., 0.8 for 20% off
  clientAppCost?: number | null;
  otherExtraCost?: number | null;
}

export interface ReceiptResult {
  valid: boolean;
  error?: string;
  firstPayment: number | null;
  discountedPayment: number | null;
  monthlyEquivalent: number | null;
  projectedAnnualCost: number | null;
  nominalCostPerGB: number | null;
  estimatedMonthsForOneTime: number | null;
  totalFirstCycleWithSoftware: number | null;
  assumptions: string[];
}

export function calculateZReceipt(input: ReceiptInput): ReceiptResult {
  const assumptions: string[] = [];

  if (input.actualPayment === null || Number.isNaN(input.actualPayment) || input.actualPayment < 0) {
    return {
      valid: false,
      error: '请输入有效的非负实际付款金额。',
      firstPayment: null,
      discountedPayment: null,
      monthlyEquivalent: null,
      projectedAnnualCost: null,
      nominalCostPerGB: null,
      estimatedMonthsForOneTime: null,
      totalFirstCycleWithSoftware: null,
      assumptions,
    };
  }

  const clientCost = input.clientAppCost && input.clientAppCost > 0 ? input.clientAppCost : 0;
  const extraCost = input.otherExtraCost && input.otherExtraCost > 0 ? input.otherExtraCost : 0;
  if (input.clientAppCost && input.clientAppCost < 0) {
    return {
      valid: false,
      error: '客户端独立授权费用不能为负数。',
      firstPayment: null,
      discountedPayment: null,
      monthlyEquivalent: null,
      projectedAnnualCost: null,
      nominalCostPerGB: null,
      estimatedMonthsForOneTime: null,
      totalFirstCycleWithSoftware: null,
      assumptions,
    };
  }
  if (input.otherExtraCost && input.otherExtraCost < 0) {
    return {
      valid: false,
      error: '其他附加费用不能为负数。',
      firstPayment: null,
      discountedPayment: null,
      monthlyEquivalent: null,
      projectedAnnualCost: null,
      nominalCostPerGB: null,
      estimatedMonthsForOneTime: null,
      totalFirstCycleWithSoftware: null,
      assumptions,
    };
  }

  let discount = 1;
  if (input.discountRate !== undefined && input.discountRate !== null) {
    if (Number.isNaN(input.discountRate) || input.discountRate <= 0 || input.discountRate > 1) {
      return {
        valid: false,
        error: '折扣系数须在 0 到 1 之间（例如 0.8 表示 8 折）。',
        firstPayment: null,
        discountedPayment: null,
        monthlyEquivalent: null,
        projectedAnnualCost: null,
        nominalCostPerGB: null,
        estimatedMonthsForOneTime: null,
        totalFirstCycleWithSoftware: null,
        assumptions,
      };
    }
    discount = input.discountRate;
  }

  const firstPayment = round2(input.actualPayment);
  const discountedPayment = round2(input.actualPayment * discount);

  const cycleMonthsMap: Record<string, number | null> = {
    monthly: 1,
    quarterly: 3,
    'semi-annual': 6,
    yearly: 12,
    biennial: 24,
    triennial: 36,
    free: 1,
    'one-time': null,
    unknown: null,
  };

  const months = cycleMonthsMap[input.billingCycle] ?? null;
  let monthlyEquivalent: number | null = null;
  let projectedAnnualCost: number | null = null;

  if (months && months > 0) {
    monthlyEquivalent = round2(discountedPayment / months);
    if (months <= 12) {
      projectedAnnualCost = round2((discountedPayment / months) * 12);
      assumptions.push(`年度估算假设按当前周期（${months}个月）连续续费且单价不变。`);
    } else {
      projectedAnnualCost = round2(discountedPayment / (months / 12));
      assumptions.push(`多年付按 ${months} 个月总价折算年均支出，首笔仍须一次性支付 ¥${discountedPayment}。`);
    }
  } else if (input.billingCycle === 'one-time') {
    assumptions.push('一次性流量包无固定月付折算价，实际支出取决于消耗速率。');
  } else {
    assumptions.push('付款周期未知，无法折算月价或年度支出。');
  }

  let nominalCostPerGB: number | null = null;
  let estimatedMonthsForOneTime: number | null = null;

  if (input.trafficGB !== null && input.trafficGB > 0) {
    if (input.trafficResetPeriod === 'one-time' || input.trafficResetPeriod === 'annual-pool') {
      nominalCostPerGB = round3(discountedPayment / input.trafficGB);
      if (input.trafficResetPeriod === 'one-time') {
        assumptions.push('一次性名义每 GB 成本 = 实际付款 ÷ 一次性总流量（不含未用完风险）。');
        if (input.expectedMonthlyUsageGB !== null && input.expectedMonthlyUsageGB > 0) {
          estimatedMonthsForOneTime = round2(input.trafficGB / input.expectedMonthlyUsageGB);
          assumptions.push(`按预计月用量 ${input.expectedMonthlyUsageGB} GB 估算可用月数，不代表品牌运营期限保证。`);
        }
      } else {
        assumptions.push('年度总流量池按全年名义额度计算每 GB 成本。');
      }
    } else if (input.trafficResetPeriod === 'monthly' && months && months > 0) {
      nominalCostPerGB = round3(discountedPayment / (input.trafficGB * months));
      assumptions.push('周期套餐名义每 GB 成本 = 周期付款 ÷（月度流量 × 周期月数），当月未用完流量不结转。');
    } else if (input.trafficResetPeriod === 'daily' && months && months > 0) {
      nominalCostPerGB = round3(discountedPayment / (input.trafficGB * months * 30));
      assumptions.push('按每日 30 天/月估算名义额度，仅供参考。');
    }
  } else {
    assumptions.push('流量额度缺失或未知，拒绝计算名义每 GB 成本。');
  }

  if (clientCost > 0 || extraCost > 0) {
    assumptions.push('软件授权或额外费用与机场套餐费用分开单列，避免混为一谈。');
  }

  return {
    valid: true,
    firstPayment,
    discountedPayment,
    monthlyEquivalent,
    projectedAnnualCost,
    nominalCostPerGB,
    estimatedMonthsForOneTime,
    totalFirstCycleWithSoftware: round2(discountedPayment + clientCost + extraCost),
    assumptions,
  };
}

export interface ShortDramaCostInput {
  episodes: number;
  finishedSecondsPerEpisode: number;
  retakeMultiplier: number; // e.g., 3 means 3x generated seconds per finished second
  billingMode: 'per-second' | 'per-credit' | 'per-generation' | 'subscription-only';
  unitPrice: number; // CNY per second / per credit / per generation
  creditsPerFinishedSecond?: number;
  generationsPerEpisode?: number;
  membershipAllocated: number;
  audioCost: number;
  assetCost: number;
  laborCost: number;
  otherCost: number;
  includeMembershipInTotal?: boolean;
}

export interface ShortDramaCostResult {
  valid: boolean;
  error?: string;
  totalFinishedSeconds: number | null;
  estimatedGeneratedSeconds: number | null;
  videoGenerationBudget: number | null;
  totalBudget: number | null;
  avgCostPerEpisode: number | null;
  notes: string[];
}

export function calculateShortDramaCost(input: ShortDramaCostInput): ShortDramaCostResult {
  const fields = [
    input.episodes,
    input.finishedSecondsPerEpisode,
    input.retakeMultiplier,
    input.unitPrice,
    input.membershipAllocated,
    input.audioCost,
    input.assetCost,
    input.laborCost,
    input.otherCost,
  ];
  if (fields.some((v) => typeof v !== 'number' || Number.isNaN(v) || !Number.isFinite(v) || v < 0)) {
    return {
      valid: false,
      error: '所有输入数值必须为非负有限数字。',
      totalFinishedSeconds: null,
      estimatedGeneratedSeconds: null,
      videoGenerationBudget: null,
      totalBudget: null,
      avgCostPerEpisode: null,
      notes: [],
    };
  }
  if (input.episodes <= 0 || input.finishedSecondsPerEpisode <= 0) {
    return {
      valid: false,
      error: '集数与每集成片时长均需大于 0。',
      totalFinishedSeconds: null,
      estimatedGeneratedSeconds: null,
      videoGenerationBudget: null,
      totalBudget: null,
      avgCostPerEpisode: null,
      notes: [],
    };
  }
  if (input.retakeMultiplier < 1) {
    return {
      valid: false,
      error: '生成及返工系数不能小于 1（至少等于成片时长）。',
      totalFinishedSeconds: null,
      estimatedGeneratedSeconds: null,
      videoGenerationBudget: null,
      totalBudget: null,
      avgCostPerEpisode: null,
      notes: [],
    };
  }

  const totalFinishedSeconds = round2(input.episodes * input.finishedSecondsPerEpisode);
  const estimatedGeneratedSeconds = round2(totalFinishedSeconds * input.retakeMultiplier);
  const notes: string[] = [
    '默认参数与示例仅用于公式演示，不代表任何 AI 平台实时报价。',
  ];

  let videoGenerationBudget = 0;
  if (input.billingMode === 'per-second') {
    videoGenerationBudget = round2(estimatedGeneratedSeconds * input.unitPrice);
    notes.push('按秒计费：视频生成预算 = 预计生成总秒数 × 每秒单价。');
  } else if (input.billingMode === 'per-credit') {
    const cps = input.creditsPerFinishedSecond ?? 0;
    if (Number.isNaN(cps) || cps <= 0) {
      return {
        valid: false,
        error: '按积分计费时请填写大于 0 的每秒预计消耗积分数（缺少积分兑换条件时不可直接换算）。',
        totalFinishedSeconds,
        estimatedGeneratedSeconds,
        videoGenerationBudget: null,
        totalBudget: null,
        avgCostPerEpisode: null,
        notes: ['缺少平台积分兑换标准时应保持未知，不能强行套用其他平台单价。'],
      };
    }
    videoGenerationBudget = round2(estimatedGeneratedSeconds * cps * input.unitPrice);
    notes.push('按积分计费：视频生成预算 = 预计生成总秒数 × 每秒消耗积分 × 单积分折算金额。');
  } else if (input.billingMode === 'per-generation') {
    const gpe = input.generationsPerEpisode ?? 0;
    if (Number.isNaN(gpe) || gpe <= 0) {
      return {
        valid: false,
        error: '按次计费时请填写大于 0 的单集生成次数（含返工）。',
        totalFinishedSeconds,
        estimatedGeneratedSeconds,
        videoGenerationBudget: null,
        totalBudget: null,
        avgCostPerEpisode: null,
        notes,
      };
    }
    videoGenerationBudget = round2(input.episodes * gpe * input.unitPrice);
    notes.push('按次计费：视频生成预算 = 集数 × 单集生成次数 × 单次费用。');
  } else {
    videoGenerationBudget = 0;
    notes.push('纯会员包月口径：视频生成额外按量费用记为 0，由会员分摊项体现成本。');
  }

  const memPart = input.includeMembershipInTotal === false ? 0 : input.membershipAllocated;
  if (input.includeMembershipInTotal === false) {
    notes.push('已勾选“会员额度已包含在按量单价内/不重复计入”，会员分摊未重复叠加至总预算。');
  }

  const totalBudget = round2(
    videoGenerationBudget + memPart + input.audioCost + input.assetCost + input.laborCost + input.otherCost
  );
  const avgCostPerEpisode = round2(totalBudget / input.episodes);

  return {
    valid: true,
    totalFinishedSeconds,
    estimatedGeneratedSeconds,
    videoGenerationBudget,
    totalBudget,
    avgCostPerEpisode,
    notes,
  };
}

function round2(n: number): number {
  return Math.round((n + Number.EPSILON) * 100) / 100;
}

function round3(n: number): number {
  return Math.round((n + Number.EPSILON) * 1000) / 1000;
}
