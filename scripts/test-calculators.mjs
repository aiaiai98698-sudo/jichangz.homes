import assert from 'node:assert/strict';
import { calculateZReceipt, calculateShortDramaCost } from '../docs/.vitepress/theme/utils/calculators.ts';

let passed = 0;

function test(name, fn) {
  fn();
  passed += 1;
  console.log(`PASS: ${name}`);
}

// 1. Z-Receipt tests
test('Z-Receipt yearly plan (光速云 轻量版 99元/年 69GB/月)', () => {
  const res = calculateZReceipt({
    billingCycle: 'yearly',
    actualPayment: 99,
    trafficGB: 69,
    trafficResetPeriod: 'monthly',
    expectedMonthlyUsageGB: 50,
    discountRate: 1,
    clientAppCost: 0,
    otherExtraCost: 0,
  });
  assert.equal(res.valid, true);
  assert.equal(res.firstPayment, 99);
  assert.equal(res.monthlyEquivalent, 8.25);
  assert.equal(res.projectedAnnualCost, 99);
  assert.equal(res.nominalCostPerGB, 0.12);
});

test('Z-Receipt one-time plan (光速云 147元/247GB)', () => {
  const res = calculateZReceipt({
    billingCycle: 'one-time',
    actualPayment: 147,
    trafficGB: 247,
    trafficResetPeriod: 'one-time',
    expectedMonthlyUsageGB: 24.7,
    clientAppCost: 21,
  });
  assert.equal(res.valid, true);
  assert.equal(res.monthlyEquivalent, null);
  assert.equal(res.estimatedMonthsForOneTime, 10);
  assert.equal(res.totalFirstCycleWithSoftware, 168);
});

test('Z-Receipt rejects negative payment and missing traffic leaves nominalCostPerGB null', () => {
  const neg = calculateZReceipt({
    billingCycle: 'monthly',
    actualPayment: -10,
    trafficGB: 100,
    trafficResetPeriod: 'monthly',
    expectedMonthlyUsageGB: 50,
  });
  assert.equal(neg.valid, false);

  const missingTraffic = calculateZReceipt({
    billingCycle: 'monthly',
    actualPayment: 30,
    trafficGB: null,
    trafficResetPeriod: 'monthly',
    expectedMonthlyUsageGB: 50,
  });
  assert.equal(missingTraffic.valid, true);
  assert.equal(missingTraffic.nominalCostPerGB, null);
});

test('Z-Receipt rejects invalid discount rate > 1 or <= 0', () => {
  const bad = calculateZReceipt({
    billingCycle: 'monthly',
    actualPayment: 25,
    trafficGB: 168,
    trafficResetPeriod: 'monthly',
    expectedMonthlyUsageGB: 50,
    discountRate: 1.5,
  });
  assert.equal(bad.valid, false);
});

// 2. AI Short Drama Cost tests
test('Short drama standard per-second example (60s * 3x * 0.5 + 10 + 5 + 60 = 165)', () => {
  const res = calculateShortDramaCost({
    episodes: 1,
    finishedSecondsPerEpisode: 60,
    retakeMultiplier: 3,
    billingMode: 'per-second',
    unitPrice: 0.5,
    membershipAllocated: 0,
    audioCost: 10,
    assetCost: 5,
    laborCost: 60,
    otherCost: 0,
  });
  assert.equal(res.valid, true);
  assert.equal(res.estimatedGeneratedSeconds, 180);
  assert.equal(res.videoGenerationBudget, 90);
  assert.equal(res.totalBudget, 165);
  assert.equal(res.avgCostPerEpisode, 165);
});

test('Short drama guards duplicate membership inclusion when toggled off', () => {
  const res = calculateShortDramaCost({
    episodes: 2,
    finishedSecondsPerEpisode: 30,
    retakeMultiplier: 2,
    billingMode: 'per-second',
    unitPrice: 0.5,
    membershipAllocated: 100,
    includeMembershipInTotal: false,
    audioCost: 0,
    assetCost: 0,
    laborCost: 0,
    otherCost: 0,
  });
  assert.equal(res.valid, true);
  assert.equal(res.totalBudget, 60);
  assert.equal(res.avgCostPerEpisode, 30);
});

test('Short drama rejects zero episodes, negative inputs, retake < 1, and missing credit conversion', () => {
  assert.equal(
    calculateShortDramaCost({
      episodes: 0,
      finishedSecondsPerEpisode: 60,
      retakeMultiplier: 2,
      billingMode: 'per-second',
      unitPrice: 0.5,
      membershipAllocated: 0,
      audioCost: 0,
      assetCost: 0,
      laborCost: 0,
      otherCost: 0,
    }).valid,
    false
  );

  assert.equal(
    calculateShortDramaCost({
      episodes: 1,
      finishedSecondsPerEpisode: 60,
      retakeMultiplier: 0.5,
      billingMode: 'per-second',
      unitPrice: 0.5,
      membershipAllocated: 0,
      audioCost: 0,
      assetCost: 0,
      laborCost: 0,
      otherCost: 0,
    }).valid,
    false
  );

  assert.equal(
    calculateShortDramaCost({
      episodes: 1,
      finishedSecondsPerEpisode: 60,
      retakeMultiplier: 2,
      billingMode: 'per-credit',
      unitPrice: 0.05,
      creditsPerFinishedSecond: 0,
      membershipAllocated: 0,
      audioCost: 0,
      assetCost: 0,
      laborCost: 0,
      otherCost: 0,
    }).valid,
    false
  );
});

console.log(`All ${passed} calculator unit tests passed.`);
