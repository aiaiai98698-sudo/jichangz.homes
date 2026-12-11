#!/usr/bin/env python3
"""
Generates bespoke, data-driven Markdown brand pages for brands #02 through #34
using data/brands.json, data/plans.json, data/evidence.json, data/facts.json,
data/questions.json, and data/data-conflicts.json.
Recommended brands (#02-#15) receive A/S-tier deep analysis with peer comparison matrices,
cashflow math breakdowns, GEO facts summaries, and static AEO Q&A sections.
Preserves Guangsuyun's hand-authored flagship page untouched.
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
BRANDS_DIR = ROOT / "docs" / "brands"

brands = json.loads((DATA_DIR / "brands.json").read_text(encoding="utf-8"))
plans = json.loads((DATA_DIR / "plans.json").read_text(encoding="utf-8"))
evidence = json.loads((DATA_DIR / "evidence.json").read_text(encoding="utf-8"))
conflicts = json.loads((DATA_DIR / "data-conflicts.json").read_text(encoding="utf-8"))
facts = json.loads((DATA_DIR / "facts.json").read_text(encoding="utf-8"))
questions = json.loads((DATA_DIR / "questions.json").read_text(encoding="utf-8"))

plans_by_brand = {}
for p in plans:
    plans_by_brand.setdefault(p["brandId"], []).append(p)

ev_by_brand = {}
for e in evidence:
    ev_by_brand.setdefault(e["brandId"], []).append(e)

facts_by_brand = {}
for f in facts:
    facts_by_brand.setdefault(f["entityId"], []).append(f)

qa_by_brand = {}
for q in questions:
    if q["category"] == "brand":
        qa_by_brand.setdefault(q["entityId"], []).append(q)

brand_by_name = {b["name"]: b for b in brands}

CYCLE_CN = {
    "monthly": "月付",
    "quarterly": "季付",
    "semi-annual": "半年付",
    "yearly": "年付",
    "biennial": "两年付",
    "triennial": "三年付",
    "one-time": "一次性",
    "free": "免费",
    "unknown": "未知",
}


def esc_yaml(s: str) -> str:
    return (s or "").replace('"', '\\"').replace("\n", " ").strip()


def esc_cell(s: str) -> str:
    return (s or "未知").replace("|", "｜").replace("\n", " ").replace("**", "").strip()


def wrap_cjk_urls(s: str) -> str:
    # Wrap raw http(s) URLs in backticks unless already wrapped, preventing accidental Markdown autolink without sponsored rel
    s = re.sub(r"(?<!`)(https?://[^\s`<>()]+)(?!`)", r" `\1` ", s)
    s = re.sub(r"  +", " ", s)
    return s.strip()


def build_peer_comparison_table(b: dict) -> str:
    peers = [b]
    comp_txt = b.get("compareTargets") or ""
    for name, peer in brand_by_name.items():
        if peer["brandId"] != b["brandId"] and name in comp_txt and peer not in peers:
            peers.append(peer)
    if len(peers) < 2:
        peers.append(brand_by_name["光速云"])
    peers = peers[:4]

    rows = [
        "| 对比品牌 | 定位与核心特征 | 月付起步参考 | 年付/一次性参考 | 协议与客户端线索 | 截图证据 |",
        "|---|---|---|---|---|---|",
    ]
    for pr in peers:
        p_list = plans_by_brand.get(pr["brandId"], [])
        m_list = [x for x in p_list if x["billingCycle"] == "monthly" and x["price"] is not None]
        y_list = [x for x in p_list if x["billingCycle"] == "yearly" and x["price"] is not None]
        o_list = [x for x in p_list if x["billingCycle"] == "one-time" and x["price"] is not None]

        m_str = f"¥{min(m_list, key=lambda x: x['price'])['price']}/月起" if m_list else "未列标准月付"
        yo_parts = []
        if y_list:
            y0 = min(y_list, key=lambda x: x["price"])
            yo_parts.append(f"年付 ¥{y0['price']}")
        if o_list:
            o0 = min(o_list, key=lambda x: x["price"])
            yo_parts.append(f"一次性 ¥{o0['price']}")
        yo_str = " / ".join(yo_parts) or "见详情"

        pev = ev_by_brand.get(pr["brandId"], [])
        ev_str = f"{len(pev)} 张截图" if pev else "无截图(未实测)"
        tech_str = " / ".join(pr["routes"] + pr["protocols"]) or "待核实"
        rows.append(
            f"| [{pr['name']}]({pr['canonicalUrl']}) | {esc_cell(pr['researchFocus'][:28])} | {m_str} | {yo_str} | {esc_cell(tech_str)} | {ev_str} |"
        )
    return "\n".join(rows)


def build_gsy_delta_note(b: dict, b_plans: list) -> str:
    gsy_yearly = 99.0
    gsy_monthly = 25.0
    parts = []
    y_list = [p for p in b_plans if p["billingCycle"] == "yearly" and p["price"] is not None]
    m_list = [p for p in b_plans if p["billingCycle"] == "monthly" and p["price"] is not None]
    o_list = [p for p in b_plans if p["billingCycle"] == "one-time" and p["price"] is not None]

    if y_list:
        y0 = min(y_list, key=lambda x: x["price"])
        diff = round(y0["price"] - gsy_yearly, 2)
        if diff < 0:
            parts.append(
                f"与光速云轻量版（¥99/年、69GB/月）对照，{b['name']} 的 **{y0['name']}（¥{y0['price']}/年）** 首付低 ¥{abs(diff)}，需同时核实 {y0['trafficGB'] or '未知'}GB 流量周期与设备条件。"
            )
        elif diff > 0:
            parts.append(
                f"相比光速云 ¥99/年基准，{b['name']} **{y0['name']}（¥{y0['price']}/年）** 年费高出 ¥{diff}，是否值回差价需对照 {b['networkSummary'] or '实际线路表现'}。"
            )
        else:
            parts.append(f"{b['name']} 年付档同为 ¥99/年，实际差异集中在每月重置上限及协议可用性。")
    if m_list:
        m0 = min(m_list, key=lambda x: x["price"])
        mdiff = round(m0["price"] - gsy_monthly, 2)
        direction = f"低 ¥{abs(mdiff)}" if mdiff < 0 else (f"高 ¥{mdiff}" if mdiff > 0 else "持平")
        parts.append(
            f"在月付首试开销上，{b['name']} 入门档 **{m0['name']}（¥{m0['price']}/月"
            + (f" / {m0['trafficGB']}GB" if m0["trafficGB"] else "")
            + f"）** 比光速云 ¥25/月档{direction}。"
        )
    if o_list:
        o0 = min(o_list, key=lambda x: x["price"])
        parts.append(
            f"一次性方案 **{o0['name']}（¥{o0['price']}）** 提供不按月重置的总量额度（"
            + (f"{o0['trafficGB']}GB" if o0["trafficGB"] else "总量待确认")
            + "），适合低频备选核验。"
        )
    if not parts:
        parts.append(
            f"{b['name']} 尚未拆分出多档标准价格记录（观察重点：{b['researchFocus']}），当前数字按档案原貌收录。"
        )
    return " ".join(parts)


def build_brand_md(b: dict, idx: int) -> str:
    bid = b["brandId"]
    b_plans = plans_by_brand.get(bid, [])
    b_ev = ev_by_brand.get(bid, [])
    b_conf = [c for c in conflicts if bid in c["brandId"].split(",")]
    b_facts = facts_by_brand.get(bid, [])
    b_qas = qa_by_brand.get(bid, [])

    seo_title = b["seo"]["title"] or f"{b['name']}机场评测与套餐价格｜找机场"
    seo_desc = b["seo"]["description"] or f"{b['name']}品牌档案、套餐价格、客户端兼容性与证据核查。"
    seo_h1 = b["seo"]["h1"] or f"{b['name']}品牌研究与套餐购买核查"

    monthly_plans = [p for p in b_plans if p["billingCycle"] == "monthly" and p["price"] is not None]
    yearly_plans = [p for p in b_plans if p["billingCycle"] == "yearly" and p["price"] is not None]
    onetime_plans = [p for p in b_plans if p["billingCycle"] == "one-time" and p["price"] is not None]
    missing_traffic = [p for p in b_plans if p["trafficGB"] is None]

    v = idx % 5

    pricing_notes = [build_gsy_delta_note(b, b_plans)]
    if monthly_plans:
        cheapest_m = min(monthly_plans, key=lambda x: x["price"])
        pricing_notes.append(
            f"月付低门槛：**{cheapest_m['name']}** 实付 ¥{cheapest_m['price']}/月"
            + (f"（名义 {cheapest_m['trafficGB']}GB" if cheapest_m["trafficGB"] else "（流量字段缺失")
            + (f"，折算 ¥{cheapest_m['nominalCostPerGB']}/GB）" if cheapest_m["nominalCostPerGB"] else "）")
            + "。"
        )
    if yearly_plans:
        y0 = min(yearly_plans, key=lambda x: x["price"])
        pricing_notes.append(
            f"年付一次性扣款为 **{y0['name']}（¥{y0['price']}）**"
            + (f"，分摊至 12 个月合 ¥{y0['monthlyEquivalent']}/月，但不可按单月拆付。" if y0["monthlyEquivalent"] else "。")
        )
    if onetime_plans:
        o0 = min(onetime_plans, key=lambda x: x["price"])
        pricing_notes.append(
            f"不限时档 **{o0['name']}** 单次实付 ¥{o0['price']}"
            + (f" 对应 {o0['trafficGB']}GB 总包（¥{o0['nominalCostPerGB']}/GB）。" if o0["trafficGB"] and o0["nominalCostPerGB"] else "。")
        )
    if missing_traffic:
        pricing_notes.append(
            f"字段完整性提醒：{b['name']} 有 {len(missing_traffic)} 条记录缺少官方流量总额数字，均保持 `null` 未估算。"
        )

    if b_plans:
        plan_table_rows = [
            "| 套餐名称 | 周期 | 实际首付 | 折合月价 | 名义流量 | 重置口径 | 名义每GB |",
            "|---|---|---:|---:|---:|---|---:|",
        ]
        for p in b_plans:
            pr_s = f"¥{p['price']}" if p["price"] is not None else esc_cell(p["priceRaw"])
            me_s = f"¥{p['monthlyEquivalent']}/月" if p["monthlyEquivalent"] is not None else "—"
            tr_s = f"{p['trafficGB']} GB" if p["trafficGB"] is not None else "待核"
            pg_s = f"¥{p['nominalCostPerGB']}" if p["nominalCostPerGB"] is not None else "—"
            plan_table_rows.append(
                f"| {esc_cell(p['name'])} | {CYCLE_CN.get(p['billingCycle'], p['billingCycle'])} | {pr_s} | {me_s} | {tr_s} | {esc_cell(p['resetRaw'] or p['trafficResetPeriod'])} | {pg_s} |"
            )
        static_plan_table = "\n".join(plan_table_rows)
    else:
        static_plan_table = (
            f"> {b['name']} 尚未录入多档结构化价格行，核心价格摘要为：`{b['summary']}`；"
            "选购前可通过 [Z-Receipt 消费成本清单](/tools/cost/) 自行录入官网实时定价做成本试算。"
        )

    if b_ev:
        ev_details = "\n".join(
            f"- 截图 `{e['evidenceId']}`（{e['observedAt']} CST）：工具 `{e['toolFamily']}`，显示协议 `{e['protocolDisplayed']}`，状态 `{e['reviewStatus']}`。"
            for e in b_ev
        )
        ev_prose = (
            f"本档案关联 **{len(b_ev)} 份** {b['name']} 原始节点测试图像（含 `0B` 超时或 `Unknown` 字段均保持原貌）：\n\n"
            f"{ev_details}\n\n"
            f"{b['name']} 截图仅反映截图时刻单探针环境结果，{['不宜直接替代本人所在城市运营商的晚高峰体验', '不能外推至全部节点与未测协议', '不作为流媒体或 AI 工具长期解锁凭据', '仅供参考节点基础连通线索', '核查全站截图汇总可移步证据中心'][v]}。"
        )
    elif b["performanceTextLog"] and "无本站" not in b["performanceTextLog"]:
        ev_prose = (
            f"{b['name']} 目前没有独立图片测试归档，仅录入档案内的历史文本摘要（`{b['performanceTextLog']}`），缺少测试时间与后端条件细节。"
        )
    else:
        ev_intros = [
            f"{b['name']} 在当前资料版本中暂无可核验测速截图（`not_tested`），所有技术参数均采自 V2.2 文本档案。",
            f"截至本轮数据核校，尚未收到与 {b['name']} 匹配的公开测速图片（`not_tested`），选购决策应优先控制首周期成本。",
            f"{b['name']} 暂无实测性能图像佐证（`not_tested`），其速率或晚高峰表现不可通过同类品牌平均水平推测。",
            f"关于 {b['name']} 的线路延迟与吞吐尚属未测状态（`not_tested`），下文侧重梳理已知费用与订阅约束。",
            f"{b['name']} 缺少图片端实测采样（`not_tested`），建议以最短可用周期验证本地电信/联通/移动晚高峰路由质量。",
        ]
        ev_prose = ev_intros[v]

    if b["isHistorical"]:
        tier_intro = (
            f"## 一、{b['name']} 历史档案与研究边界\n\n"
            f"**{b['name']}（展示序 #{b['displayOrder']:02d}）归入 V2.2 附录 A 历史样本库。** "
            f"该档案聚焦 `{b['researchFocus']}` 的历史定价轨迹，不参与现行价格榜单，亦不挂载商用跳转入口；"
            "筛选在售服务可前往 [Z-Finder 工作台](/find/) 或参考 [推荐合集](/recommend/)。"
        )
    elif b["isCommercialRecommended"]:
        rec_openers = [
            f"位列 15 家商业展示清单第 #{b['displayOrder']:02d} 位的 **{b['name']}**，主要供用户在“{b['researchFocus']}”维度进行横向核算。",
            f"**{b['name']}**（商业序 #{b['displayOrder']:02d}）的资料评估围绕 **{b['researchFocus']}** 展开；展示次序与网络速率无因果关系。",
            f"作为商业推荐阵营成员（#{b['displayOrder']:02d}），**{b['name']}** 的档案亮点与局限集中于 **{b['researchFocus']}**，可借助 [Z-Compare](/compare/) 与同类品牌同栏比较。",
            f"本篇重点拆解 **{b['name']}（#{b['displayOrder']:02d}）** 的收费台阶、协议线索及实测边界，核心聚焦 **{b['researchFocus']}**。",
            f"围绕 **{b['researchFocus']}** 这一消费场景，本文梳理了商业展示序列 #{b['displayOrder']:02d} **{b['name']}** 的全部已知事实与缺失项。",
        ]
        tier_intro = f"## 一、{b['name']} 研究定位与决策看点\n\n{rec_openers[v]} 建议同步打开 [Z-Receipt 成本计算](/tools/cost/) 估算年支出与单位流量开销，并与 `{b['compareTargets'] or '光速云及同类档位'}` 交叉比对。"
    else:
        norm_openers = [
            f"**{b['name']}** 位于普通收录列表第 #{b['displayOrder']:02d} 位，未设为商业主推；样本重点为 **{b['researchFocus']}**。",
            f"作为 19 家常规对照样本之一，**{b['name']}（#{b['displayOrder']:02d}）** 的资料要点涵盖 **{b['researchFocus']}**。",
            f"本文完整收录 **{b['name']}（普通序 #{b['displayOrder']:02d}）** 的价格记录与限制条款，主要覆盖 **{b['researchFocus']}**。",
            f"**{b['name']}（#{b['displayOrder']:02d}）** 归类为一般收录档案，未做商业优先排序，供查证 **{b['researchFocus']}** 的真实条件。",
            f"出于完整市场采样目的，本页归档 **{b['name']}（#{b['displayOrder']:02d}）** 围绕 **{b['researchFocus']}** 的原始条款与不确定性提示。",
        ]
        tier_intro = f"## 一、{b['name']} 普通收录定位与样本说明\n\n{norm_openers[v]}"

    geo_facts_block = ""
    distinctive_facts = [
        fc for fc in b_facts
        if not any(fc["factId"].endswith(suf) for suf in ("-identity", "-performance", "-availability"))
    ]
    if distinctive_facts:
        f_lines = []
        for fc in distinctive_facts:
            rel_short = fc["relation"].split("→")[-1].strip()
            f_lines.append(
                f"- **`{fc['factId']}`（{esc_cell(rel_short)}）**：{wrap_cjk_urls(esc_cell(fc['value']))}（{esc_cell(fc['status'])}）"
            )
        geo_facts_block = f"\n### {b['name']} 核心实体事实索引\n\n" + "\n".join(f_lines) + "\n"

    deep_recommended_section = ""
    if b["isCommercialRecommended"]:
        peer_table = build_peer_comparison_table(b)
        coupon_hint = (
            f"档案记载折扣线索 `{b['couponCode']}`，下单核对折后净额时注意确认优惠仅限首购或含续费。"
            if b["couponCode"]
            else "档案未列长期固定优惠码，建议以结账页实时金额为准。"
        )
        proto_hint = (
            f"{b['name']} 资料涉及 `{' / '.join(b['protocols'])}` 协议与 `{b['clientSummary'] or '待确认订阅'}`，导入前可在 [客户端兼容矩阵](/compatibility/) 确认桌面/移动端内核版本是否匹配。"
            if b["protocols"] or b["clientSummary"]
            else f"{b['name']} 的客户端支持格式尚未明确，购买短周期套餐后需及时查阅面板订阅导入说明（遇到问题可参看 [故障排查中心](/diagnostics/)）。"
        )
        deep_recommended_section = f"""
## 五、{b['name']} 与同类参照品牌静态对照

下表将 {b['name']} 与关联参照对象并列呈现（动态增删与多档混比请使用 [Z-Compare](/compare/)）：

{peer_table}

- **客户端与优惠实操**：{proto_hint} {coupon_hint} 若您主要依赖 AI 网页端或海外流媒体服务，仍须核对具体地区节点策略与账号原生资格，不宜将产品说明中的场景词视作全部节点长期承诺。"""

    qa_block = ""
    if b_qas:
        q_items = []
        for q in b_qas:
            q_txt = esc_cell(q["question"]).rstrip("？?") + "？"
            ans_txt = wrap_cjk_urls(esc_cell(q["answer"]))
            ans_txt = ans_txt.replace(
                "只按可比事实研究，未知项不评分，历史与现行数据不混排。",
                f"对 {b['name']} 仅按已确认档位与可核对属性比对，缺失参数标注未知。"
            )
            q_items.append(f"### {q_txt}\n\n{ans_txt}\n")
        sec_idx = "七" if b["isCommercialRecommended"] else "六"
        qa_block = f"\n## {sec_idx}、{b['name']} 常见消费问答（AEO）\n\n" + "\n".join(q_items)

    conflict_block = ""
    if b_conf:
        items = "\n".join(f"- **{wrap_cjk_urls(c['summary'])}**：{wrap_cjk_urls(c['resolution'])}" for c in b_conf)
        sec_no = "六" if b["isCommercialRecommended"] else "五"
        conflict_block = f"\n## {sec_no}、{b['name']} 资料冲突与口径说明\n\n{items}\n"

    raw_lines = []
    for l in b["rawArchiveSection"].splitlines():
        ls = l.strip()
        if ls.startswith("- "):
            ls = ls.replace("**", "")
            raw_lines.append(wrap_cjk_urls(ls))
    feature_bullets = "\n".join(raw_lines[:12]) if raw_lines else f"- 研究维度：{b['researchFocus']}\n- 线路线索：{b['networkSummary'] or '待补充'}"

    tech_h2 = [
        f"## 二、{b['name']} 基础技术资料与档案要点",
        f"## 二、{b['name']} 基础设施线索与限制参数",
        f"## 二、{b['name']} 品牌规格与原始档案记录",
        f"## 二、{b['name']} 已知技术条件与边界说明",
        f"## 二、{b['name']} 档案参数拆解与客户端范围",
    ][v]

    price_h2 = [
        f"## 三、{b['name']} 价格结构与实际首付测算",
        f"## 三、{b['name']} 套餐档位与流量重置口径",
        f"## 三、{b['name']} 计费周期与单位成本明细",
        f"## 三、{b['name']} 套餐金额、折合月价及核对点",
        f"## 三、{b['name']} 费用明细与全量套餐表",
    ][v]

    ev_h2 = [
        f"## 四、{b['name']} 测试截图与局限汇总",
        f"## 四、{b['name']} 性能证据现状与风险提示",
        f"## 四、{b['name']} 客观证据留存及已知缺口",
        f"## 四、{b['name']} 实测状态盘点与选购约束",
        f"## 四、{b['name']} 历史性能记录与买前核查",
    ][v]

    extra_route_link = [
        "[全站价格总览](/pricing/) · [Z-Compare 比较](/compare/)",
        "[Z-Finder 筛选](/find/) · [客户端兼容](/compatibility/)",
        "[年付专题研究](/pricing/yearly/) · [风险情报中心](/intel/)",
        "[Z-Receipt 成本清单](/tools/cost/) · [故障诊断](/diagnostics/)",
        "[证据中心汇总](/evidence/) · [推荐品牌清单](/recommend/)",
    ][v]

    md = f"""---
title: "{esc_yaml(seo_title)}"
description: "{esc_yaml(seo_desc)}"
updatedAt: 2026-12-11
schemaType: Article
---

# {seo_h1}

<BrandDetailWidget brand-id="{bid}" />

{tier_intro}

{tech_h2}

- **实体名称**：{b['name']}（`{bid}`）｜**建档年份**：{f"{b['foundedYear']} 年" if b['foundedYear'] else "原资料未记成立年份"}
- **网络与协议**：{b['networkSummary'] or '未披露完整线路明细'}
- **订阅与客户端**：{b['clientSummary'] or '需查看官网实际订阅说明'}
- **AI/流媒体声明**：{b['availabilityVendorClaim'] or '无可靠公开支持列表（均未经独立复测）'}

### 原文本摘录重点

{feature_bullets}
{geo_facts_block}
{price_h2}

{chr(10).join('- ' + x for x in pricing_notes)}

{static_plan_table}

{ev_h2}

{ev_prose}

- **{b['name']} 主要已知约束**：{b['limitsSummary'] or '在售状态、退款条款及并发设备限制仍待逐项核实。'}
- **延伸核对入口**：{extra_route_link}
{deep_recommended_section}
{conflict_block}
{qa_block}
"""
    return md


def main():
    count = 0
    for idx, b in enumerate(brands):
        if b["brandId"] == "guangsuyun":
            continue
        slug = b["slug"]
        target_dir = BRANDS_DIR / slug
        target_dir.mkdir(parents=True, exist_ok=True)
        md_content = build_brand_md(b, idx)
        (target_dir / "index.md").write_text(md_content, encoding="utf-8")
        count += 1
        if b["isCommercialRecommended"]:
            print(f"  [REC #{b['displayOrder']:02d}] {len(md_content):>5} chars  /brands/{slug}/")
    print(f"Generated {count} brand Markdown pages (plus Guangsuyun flagship = {count + 1} total).")


if __name__ == "__main__":
    main()
