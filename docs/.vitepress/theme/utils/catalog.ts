import brandsRaw from '../../../../data/brands.json';
import plansRaw from '../../../../data/plans.json';
import affiliateRaw from '../../../../data/affiliate-links.json';
import clientsRaw from '../../../../data/clients.json';
import aiToolsRaw from '../../../../data/ai-tools.json';
import freeResourcesRaw from '../../../../data/free-resources.json';
import shortDramaToolsRaw from '../../../../data/short-drama-tools.json';
import shortDramaWorkflowsRaw from '../../../../data/short-drama-workflows.json';
import networkEntitiesRaw from '../../../../data/network-entities.json';
import evidenceRaw from '../../../../data/evidence.json';
import factsRaw from '../../../../data/facts.json';
import questionsRaw from '../../../../data/questions.json';
import conflictsRaw from '../../../../data/data-conflicts.json';
import auditSummaryRaw from '../../../../data/audit-summary.json';

export interface BrandRecord {
  brandId: string;
  slug: string;
  name: string;
  displayOrder: number;
  isPrimary: boolean;
  isCommercialRecommended: boolean;
  tier: string;
  canonicalUrl: string;
  foundedYear: number | null;
  researchFocus: string;
  seo: {
    title: string;
    h1: string;
    description: string;
    searchIntent: string;
    infoGain: string;
  };
  summary: string;
  protocols: string[];
  routes: string[];
  hasCustomClient: boolean;
  supportsThirdPartySub: boolean;
  clientSummary: string;
  networkSummary: string;
  limitsSummary: string;
  performanceTextLog: string;
  availabilityVendorClaim: string;
  compareTargets: string;
  offerSummary: string;
  couponCode: string | null;
  registrationUrl: string | null;
  planIds: string[];
  isHistorical: boolean;
  dataStatus: string;
  verificationStatus: string;
  sourceId: string;
  sourceLines: string;
  rawArchiveSection: string;
  keywordCount: number;
  questionCount: number;
}

export interface PlanRecord {
  planId: string;
  brandId: string;
  brandName: string;
  name: string;
  billingCycle: 'monthly' | 'quarterly' | 'semi-annual' | 'yearly' | 'biennial' | 'triennial' | 'one-time' | 'free' | 'unknown';
  billingCycleRaw: string | null;
  price: number | null;
  priceRaw: string;
  currency: string;
  monthlyEquivalent: number | null;
  trafficGB: number | null;
  trafficRaw: string;
  trafficResetPeriod: 'monthly' | 'daily' | 'annual-pool' | 'one-time' | 'unknown';
  resetRaw: string | null;
  nominalCostPerGB: number | null;
  saleStatus: string;
  dataStatus: string;
  sourceId: string;
  sourceLine: number;
  notes: string | null;
}

export interface AffiliateRecord {
  brandId: string;
  brandName: string;
  displayOrder: number;
  isRecommended: boolean;
  url: string | null;
  rawUrls: string[];
  couponCode: string | null;
  status: string;
  disclosure: string;
  rel: string;
}

export const brands = brandsRaw as BrandRecord[];
export const plans = plansRaw as PlanRecord[];
export const affiliateLinks = affiliateRaw as AffiliateRecord[];
export const clients = clientsRaw as Array<{
  clientId: string;
  order: number;
  name: string;
  platforms: string[];
  platformRaw: string;
  officialUrl: string;
  checkedInfo: string;
  facts: string;
  researchFocus: string;
  intro: string;
  cores: string[];
  canonicalUrl: string;
}>;
export const aiTools = aiToolsRaw as Array<{
  toolId: string;
  code: string;
  name: string;
  category: string;
  provider: string;
  officialUrl: string;
  statusText: string;
  isHistorical: boolean;
  intro: string;
  researchTask: string;
  limitations: string;
  canonicalUrl: string;
}>;
export const freeResources = freeResourcesRaw as Array<{
  resourceId: string;
  code: string;
  name: string;
  provider: string;
  category: string;
  platform: string;
  officialUrl: string;
  verifyStatus: string;
  freeType: string;
  intro: string;
  limitations: string;
  canonicalUrl: string;
  linkedAiToolId?: string;
}>;
export const shortDramaTools = shortDramaToolsRaw as Array<{
  toolId: string;
  code: string;
  name: string;
  category: string;
  categoryRoute: string;
  productType: string;
  officialUrl: string;
  statusText: string;
  sourceStatus: string;
  testStatus: string;
  shortDramaRole: string;
  tutorialTask: string;
  limitations: string;
  compareTargets: string;
  canonicalUrl: string;
  existingEntityId: string | null;
  primaryCanonicalUrl: string;
}>;
export const shortDramaWorkflows = shortDramaWorkflowsRaw;
export const networkEntities = networkEntitiesRaw;
export const evidenceRecords = evidenceRaw as Array<{
  evidenceId: string;
  brandId: string;
  brandName: string;
  type: string;
  title: string;
  file: string;
  previewFile?: string;
  originalFilename: string;
  observedAt: string;
  timezone: string;
  protocolDisplayed: string;
  toolFamily: string;
  dateConfidence: string;
  dataStatus: string;
  sourceType: string;
  reviewStatus: string;
  limitations: string[];
  caption: string;
  altText: string;
  attributionConfirmed: boolean;
}>;
export const facts = factsRaw;
export const questions = questionsRaw as Array<{
  questionId: string;
  entityId: string;
  category: string;
  question: string;
  answer: string;
  canonicalUrl: string;
  status: string;
}>;
export const dataConflicts = conflictsRaw;
export const auditSummary = auditSummaryRaw;

export function getBrandBySlug(slug: string): BrandRecord | undefined {
  return brands.find((b) => b.slug === slug || b.brandId === slug);
}

export function getPlansForBrand(brandId: string): PlanRecord[] {
  return plans.filter((p) => p.brandId === brandId);
}

export function getEvidenceForBrand(brandId: string) {
  return evidenceRecords.filter((e) => e.brandId === brandId);
}

export function getAffiliateForBrand(brandId: string): AffiliateRecord | undefined {
  return affiliateLinks.find((a) => a.brandId === brandId);
}

export function getQuestionsForEntity(entityId: string) {
  return questions.filter((q) => q.entityId === entityId);
}

export const BILLING_CYCLE_LABELS: Record<string, string> = {
  monthly: '月付',
  quarterly: '季付',
  'semi-annual': '半年付',
  yearly: '年付',
  biennial: '两年付',
  triennial: '三年付',
  'one-time': '一次性',
  free: '免费',
  unknown: '未知',
};

export const RESET_PERIOD_LABELS: Record<string, string> = {
  monthly: '每月重置',
  daily: '每日重置',
  'annual-pool': '年度总池',
  'one-time': '一次性总量',
  unknown: '待核实',
};

/**
 * Fixed 4-tier cards for 光速云 on homepage (never dynamically sorted/personalized).
 */
export const GUANGSUYUN_FIXED_4_PLANS = [
  {
    planId: 'guangsuyun-p01',
    name: '极速版',
    cycleLabel: '月付',
    priceDisplay: '¥25 / 月',
    trafficDisplay: '168 GB / 月',
    note: 'IPLC 资料标注 · 1倍流量 · 不限设备（依官方条款）',
  },
  {
    planId: 'guangsuyun-p03',
    name: '量子版',
    cycleLabel: '月付',
    priceDisplay: '¥68 / 月',
    trafficDisplay: '568 GB / 月',
    note: '大流量月付档 · 适合高频 AI / 跨区办公研究',
  },
  {
    planId: 'guangsuyun-p06',
    name: '轻量版',
    cycleLabel: '年付',
    priceDisplay: '¥99 / 年',
    trafficDisplay: '69 GB / 月',
    note: '年付折合约 ¥8.25 / 月（实际首付 ¥99，原资料不打折）',
  },
  {
    planId: 'guangsuyun-p07',
    name: '致敬斯诺克147永久套餐',
    cycleLabel: '一次性',
    priceDisplay: '¥147 / 次',
    trafficDisplay: '247 GB 总流量',
    note: '一次性总额度（非无限流量，原资料注明不打折）',
  },
];
