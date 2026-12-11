#!/usr/bin/env python3
"""
Builds verified, CJK-safe static Markdown tables and AEO Q&A blocks from data/*.json
for injection into the 30 primary & secondary hub pages so crawlers and users
get 100% static-HTML readable facts alongside deep editorial SOPs.
"""

import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
OUT = ROOT / "research" / "static_blocks"
OUT.mkdir(parents=True, exist_ok=True)

brands = json.loads((DATA / "brands.json").read_text(encoding="utf-8"))
plans = json.loads((DATA / "plans.json").read_text(encoding="utf-8"))
clients = json.loads((DATA / "clients.json").read_text(encoding="utf-8"))
ai_tools = json.loads((DATA / "ai-tools.json").read_text(encoding="utf-8"))
free_res = json.loads((DATA / "free-resources.json").read_text(encoding="utf-8"))
sd_tools = json.loads((DATA / "short-drama-tools.json").read_text(encoding="utf-8"))
evidence = json.loads((DATA / "evidence.json").read_text(encoding="utf-8"))
questions = json.loads((DATA / "questions.json").read_text(encoding="utf-8"))
conflicts = json.loads((DATA / "data-conflicts.json").read_text(encoding="utf-8"))
net_entities = json.loads((DATA / "network-entities.json").read_text(encoding="utf-8"))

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

RESET_CN = {
    "monthly": "每月重置",
    "daily": "每日重置",
    "annual-pool": "年度总池",
    "one-time": "一次性总量",
    "unknown": "待核实",
}

plans_by_brand = {}
for p in plans:
    plans_by_brand.setdefault(p["brandId"], []).append(p)

ev_by_brand = {}
for e in evidence:
    ev_by_brand.setdefault(e["brandId"], []).append(e)


def esc_cell(s: str) -> str:
    return (s or "未知").replace("|", "｜").replace("\n", " ").replace("**", "").strip()


def make_brands_table(subset: list, title_note: str = "") -> str:
    rows = [
        "| 展示序 | 品牌名称 | 收录属性 | 套餐档数 | 线路与协议记录 | 客户端条件摘要 | 截图证据 |",
        "|---:|---|---|---:|---|---|---|",
    ]
    for b in subset:
        bid = b["brandId"]
        bplans = plans_by_brand.get(bid, [])
        bev = ev_by_brand.get(bid, [])
        tech = " / ".join(b["routes"] + b["protocols"]) or "待核实"
        ev_label = f"{len(bev)} 张 ({'含待核归属' if any(not x['attributionConfirmed'] for x in bev) else 'review-required'})" if bev else "无截图(未实测)"
        status_lbl = "历史档案" if b["isHistorical"] else ("第一主推" if b["isPrimary"] else ("商业推荐" if b["isCommercialRecommended"] else "普通收录"))
        rows.append(
            f"| #{b['displayOrder']:02d} | [{b['name']}]({b['canonicalUrl']}) | {status_lbl} | {len(bplans)} 档 | {esc_cell(tech)} | {esc_cell(b['clientSummary'][:46])} | {ev_label} |"
        )
    return "\n".join(rows)


def make_plans_table(subset: list, limit: int = 120) -> str:
    rows = [
        "| 品牌 | 套餐名称 | 周期 | 实际付款 | 折合月价 | 名义流量 | 重置口径 | 名义每GB | 档案行号 |",
        "|---|---|---|---:|---:|---:|---|---:|---:|",
    ]
    for p in subset[:limit]:
        b_link = f"[{p['brandName']}](/brands/{p['brandId']}/)"
        # Map brandId to actual canonical slug
        b_obj = next((x for x in brands if x["brandId"] == p["brandId"]), None)
        if b_obj:
            b_link = f"[{p['brandName']}]({b_obj['canonicalUrl']})"
        price_s = f"¥{p['price']}" if p["price"] is not None else esc_cell(p["priceRaw"])
        meq_s = f"¥{p['monthlyEquivalent']}/月" if p["monthlyEquivalent"] is not None else "不适用"
        tr_s = f"{p['trafficGB']} GB" if p["trafficGB"] is not None else "缺失(null)"
        pgb_s = f"¥{p['nominalCostPerGB']}" if p["nominalCostPerGB"] is not None else "未知"
        rows.append(
            f"| {b_link} | {esc_cell(p['name'])} | {CYCLE_CN.get(p['billingCycle'], p['billingCycle'])} | {price_s} | {meq_s} | {tr_s} | {RESET_CN.get(p['trafficResetPeriod'], '待核')} | {pgb_s} | #{p['sourceLine']} |"
        )
    return "\n".join(rows)


def make_clients_table() -> str:
    rows = [
        "| 序号 | 客户端名称 | 支持系统 | 核心内核线索 | 研究方向与定位 | 官方入口 |",
        "|---:|---|---|---|---|---|",
    ]
    for c in clients:
        plats = " / ".join(c["platforms"])
        cores = " / ".join(c["cores"]) or "官方内置/依版本"
        rows.append(
            f"| {c['order']:02d} | {esc_cell(c['name'])} | {esc_cell(plats)} | {esc_cell(cores)} | {esc_cell(c['researchFocus'])} | [官方项目/商店]({c['officialUrl']}) |"
        )
    return "\n".join(rows)


def make_evidence_table() -> str:
    rows = [
        "| 证据 ID | 关联品牌 | 测试时间 (CST) | 显示协议 | 测试环境与工具 | 归属与审核状态 |",
        "|---|---|---|---|---|---|",
    ]
    for e in evidence:
        att = "measured · review-required" if e["attributionConfirmed"] else "图面未含品牌标识 / 待核归属"
        rows.append(
            f"| `{e['evidenceId']}` | [{e['brandName']}](/brands/{e['brandId']}/) | {e['observedAt']} | {esc_cell(e['protocolDisplayed'])} | {esc_cell(e['toolFamily'])} | {att} |"
        )
    return "\n".join(rows)


def make_ai_table() -> str:
    rows = [
        "| 编号 | 工具名称 | 分类 | 提供方 | 核心用途与研究任务 | 官方入口 |",
        "|---|---|---|---|---|---|",
    ]
    for t in ai_tools:
        rows.append(
            f"| `{t['code']}` | {esc_cell(t['name'])} | {esc_cell(t['category'])} | {esc_cell(t['provider'])} | {esc_cell(t['intro'][:58])} | [官方入口]({t['officialUrl']}) |"
        )
    return "\n".join(rows)


def make_free_table() -> str:
    rows = [
        "| 编号 | 资源名称 | 所属分类 | 提供方 | 免费口径 | 核心限制摘要 | 官方入口 |",
        "|---|---|---|---|---|---|---|",
    ]
    for r in free_res:
        rows.append(
            f"| `{r['code']}` | {esc_cell(r['name'])} | {esc_cell(r['category'])} | {esc_cell(r['provider'])} | {esc_cell(r['freeType'])} | {esc_cell(r['limitations'][:48])} | [官方入口]({r['officialUrl']}) |"
        )
    return "\n".join(rows)


def make_sd_table() -> str:
    rows = [
        "| 编号 | 工具名称 | 工序分类 | 产品形态 | 来源状态 | 核心研究定位 |",
        "|---|---|---|---|---|---|",
    ]
    for s in sd_tools:
        st_cn = "官方正文" if s["sourceStatus"] == "official_body" else ("入口有限" if s["sourceStatus"] == "official_entry" else "候选待核")
        rows.append(
            f"| `{s['code']}` | [{esc_cell(s['name'])}]({s['officialUrl']}) | {esc_cell(s['category'])} | {esc_cell(s['productType'])} | {st_cn} | {esc_cell(s['shortDramaRole'][:56])} |"
        )
    return "\n".join(rows)


def make_qa_blocks(q_list: list, heading_prefix: str = "### ") -> str:
    out = []
    for q in q_list:
        qt = esc_cell(q["question"]).rstrip("？?") + "？"
        at = esc_cell(q["answer"])
        # Wrap bare URLs in inline code with spacing so they never touch CJK punctuation
        at = re.sub(r"(https?://[^\s`。，；、（）()]+)", r" `\1` ", at)
        at = re.sub(r"\s{2,}", " ", at).strip()
        out.append(f"{heading_prefix}{qt}\n\n{at}\n")
    return "\n".join(out)


def main():
    blocks = {
        "brands_rec_15.md": make_brands_table([b for b in brands if b["isCommercialRecommended"]]),
        "brands_other_19.md": make_brands_table([b for b in brands if not b["isCommercialRecommended"]]),
        "brands_all_34.md": make_brands_table(brands),
        "plans_monthly_active.md": make_plans_table([p for p in plans if p["billingCycle"] == "monthly" and p["saleStatus"] != "historical"]),
        "plans_yearly_active.md": make_plans_table([p for p in plans if p["billingCycle"] == "yearly" and p["saleStatus"] != "historical"]),
        "plans_onetime_active.md": make_plans_table([p for p in plans if p["billingCycle"] == "one-time" and p["saleStatus"] != "historical"]),
        "plans_historical.md": make_plans_table([p for p in plans if p["saleStatus"] == "historical"]),
        "plans_all_part1.md": make_plans_table(plans[:116], limit=116),
        "plans_all_part2.md": make_plans_table(plans[116:], limit=120),
        "clients_all_28.md": make_clients_table(),
        "evidence_all_23.md": make_evidence_table(),
        "ai_all_45.md": make_ai_table(),
        "free_all_48.md": make_free_table(),
        "sd_all_40.md": make_sd_table(),
        "qa_brand_top.md": make_qa_blocks([q for q in questions if q["category"] == "brand"][:24]),
        "qa_brand_mid.md": make_qa_blocks([q for q in questions if q["category"] == "brand"][24:48]),
        "qa_brand_more.md": make_qa_blocks([q for q in questions if q["category"] == "brand"][48:72]),
        "qa_client_all.md": make_qa_blocks([q for q in questions if q["category"] == "client"][:28]),
        "qa_ai_all.md": make_qa_blocks([q for q in questions if q["category"] == "ai-tool"][:28]),
        "qa_free_all.md": make_qa_blocks([q for q in questions if q["category"] == "free-resource"][:28]),
        "qa_sd_topic_20.md": make_qa_blocks([q for q in questions if q["category"] == "short-drama-topic"]),
        "qa_sd_tools.md": make_qa_blocks([q for q in questions if q["category"] == "short-drama-tool"][:24]),
    }

    # Add per-category short-drama static tables & QAs
    sd_cat_map = {
        "script": "剧本策划与故事开发",
        "image": "角色设计与分镜图像",
        "video": "视频生成模型与创作平台",
        "studio": "一站式创作与短剧工作室",
        "audio": "配音、音乐与音频制作",
        "editing": "剪辑、字幕与画质交付",
    }
    for key, cat_name in sd_cat_map.items():
        cat_tools = [s for s in sd_tools if s["category"] == cat_name]
        cat_ids = {s["toolId"] for s in cat_tools}
        cat_qas = [q for q in questions if q["category"] == "short-drama-tool" and q["entityId"] in cat_ids]
        t_rows = [
            "| 编号 | 工具名称 | 产品形态 | 来源状态 | 核心短剧研究定位 | 局限与核查重点 |",
            "|---|---|---|---|---|---|",
        ]
        for s in cat_tools:
            st_cn = "官方正文" if s["sourceStatus"] == "official_body" else ("入口有限" if s["sourceStatus"] == "official_entry" else "候选待核")
            t_rows.append(
                f"| `{s['code']}` | [{esc_cell(s['name'])}]({s['officialUrl']}) | {esc_cell(s['productType'])} | {st_cn} | {esc_cell(s['shortDramaRole'])} | {esc_cell(s['limitations'])} |"
            )
        blocks[f"sd_cat_{key}.md"] = "\n".join(t_rows)
        blocks[f"qa_sd_cat_{key}.md"] = make_qa_blocks(cat_qas)
    for name, content in blocks.items():
        (OUT / name).write_text(content, encoding="utf-8")
    print(f"Generated {len(blocks)} verified static blocks in research/static_blocks/")


if __name__ == "__main__":
    main()
