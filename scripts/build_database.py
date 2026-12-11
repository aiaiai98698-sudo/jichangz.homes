#!/usr/bin/env python3
"""
Deterministic parser for all 9 ZhaoJichang source archives + speedtest evidence assets.
Preserves all raw TXT files untouched; generates normalized JSON datasets in data/,
copies read-only evidence images into docs/public/evidence/, and outputs audit metrics.
"""

import csv
import hashlib
import json
import os
import re
import shutil
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
RESEARCH_DIR = ROOT / "research"
REPORTS_DIR = ROOT / "reports"
PUBLIC_EVIDENCE_DIR = ROOT / "docs" / "public" / "evidence"

SRC_DOCS = Path(os.environ.get("SRC_DOCS", "sources/brands-docs"))
SRC_SPEEDTEST = Path(os.environ.get("SRC_SPEEDTEST", "sources/speedtest-pack"))
SRC_GSY_IMAGES = Path(os.environ.get("SRC_GSY_IMAGES", "sources/guangsuyun-images"))

DATA_DIR.mkdir(parents=True, exist_ok=True)
RESEARCH_DIR.mkdir(parents=True, exist_ok=True)
REPORTS_DIR.mkdir(parents=True, exist_ok=True)
PUBLIC_EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)


def slugify(text: str) -> str:
    s = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")
    return s or "item"


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest().upper()


def parse_price_value(price_str: str):
    if not price_str:
        return None, "CNY"
    s = price_str.strip()
    currency = "CNY"
    if "$" in s or "USD" in s.upper():
        currency = "USD"
    m = re.search(r"(\d+(?:\.\d+)?)", s)
    if not m:
        return None, currency
    return float(m.group(1)), currency


def parse_traffic_gb(traffic_str: str):
    if not traffic_str:
        return None, None
    s = traffic_str.strip()
    if any(k in s for k in ["未知", "缺失", "未提供", "不详", "-"]) and not re.search(r"\d", s):
        return None, s
    m_tb = re.search(r"(\d+(?:\.\d+)?)\s*(?:TB|T)\b", s, re.I)
    if m_tb:
        return round(float(m_tb.group(1)) * 1024, 2), s
    m_gb = re.search(r"(\d+(?:\.\d+)?)\s*(?:GB|G)\b", s, re.I)
    if m_gb:
        return float(m_gb.group(1)), s
    m_mb = re.search(r"(\d+(?:\.\d+)?)\s*(?:MB|M)\b", s, re.I)
    if m_mb:
        return round(float(m_mb.group(1)) / 1024, 3), s
    return None, s


def classify_billing_cycle(cycle_str: str, price_str: str, traffic_str: str, name_str: str) -> str:
    combined = f"{cycle_str} {price_str} {traffic_str} {name_str}"
    if "免费" in combined and ("0" in price_str or "免费" in price_str):
        return "free"
    if any(k in combined for k in ["一次性", "永久", "不限时", "流量包", "按量"]):
        return "one-time"
    if "三年" in combined or "3年" in combined:
        return "triennial"
    if "两年" in combined or "2年" in combined:
        return "biennial"
    if "年付" in combined or "/年" in combined or "365天" in combined or "全年" in combined:
        return "yearly"
    if "半年" in combined:
        return "semi-annual"
    if "季付" in combined or "/季" in combined:
        return "quarterly"
    if "月付" in combined or "/月" in combined:
        return "monthly"
    return "unknown"


def parse_brands_v22():
    path = SRC_DOCS / "推广机场品牌清单_SEO_GEO_AEO全品牌增强版_V2.2.txt"
    text = path.read_text(encoding="utf-8")
    lines = text.splitlines()

    # Parse master index table from section 01
    index_map = {}
    in_idx = False
    for line in lines:
        if line.startswith("## 01｜品牌总索引"):
            in_idx = True
            continue
        if in_idx and line.startswith("---"):
            break
        if in_idx and line.startswith("|") and not line.startswith("| 展示序") and not line.startswith("|---"):
            cols = [c.strip() for c in line.strip("|").split("|")]
            if len(cols) >= 6 and cols[0].isdigit():
                order = int(cols[0])
                name = cols[1]
                tier = cols[2]
                canonical = cols[3].strip("`")
                orig_idx = int(cols[4]) if cols[4].isdigit() else None
                direction = cols[5]
                slug = canonical.strip("/").split("/")[-1]
                index_map[order] = {
                    "displayOrder": order,
                    "name": name,
                    "tier": tier,
                    "canonicalUrl": canonical,
                    "slug": slug,
                    "originalArchiveLine": orig_idx,
                    "researchFocus": direction,
                }

    # Split brand sections ## 01｜光速云 ... ## 34｜边缘节点
    section_starts = []
    for i, line in enumerate(lines):
        m = re.match(r"^## (\d{2})｜(.+?) · (第一主推|重点商业推荐|其他收录)$", line)
        if m:
            section_starts.append((i, int(m.group(1)), m.group(2).strip(), m.group(3).strip()))

    # Find end of brand 34 (before ## 附录 A)
    end_idx = len(lines)
    for i, line in enumerate(lines):
        if line.startswith("## 附录 A"):
            end_idx = i
            break

    brands = []
    plans = []
    raw_price_rows = []
    brand_keywords = []
    brand_questions = []
    facts = []
    affiliate_links = []

    for idx, (start_line, order, b_name, b_tier) in enumerate(section_starts):
        stop_line = section_starts[idx + 1][0] if idx + 1 < len(section_starts) else end_idx
        sec_lines = lines[start_line:stop_line]
        sec_text = "\n".join(sec_lines)

        # Entity ID
        m_id = re.search(r"\*\*实体 ID：\*\*\s*`([^`]+)`", sec_text)
        brand_id = m_id.group(1) if m_id else slugify(b_name)
        idx_meta = index_map.get(order, {})
        canonical_url = idx_meta.get("canonicalUrl", f"/brands/{brand_id}/")

        # Subsections A..H
        def extract_sub(letter: str) -> str:
            pat = rf"^### {letter}\. .+$"
            s_i = None
            e_i = len(sec_lines)
            for j, l in enumerate(sec_lines):
                if re.match(pat, l):
                    s_i = j + 1
                elif s_i is not None and re.match(r"^### [A-H]\. ", l):
                    e_i = j
                    break
            return "\n".join(sec_lines[s_i:e_i]).strip() if s_i is not None else ""

        sub_a = extract_sub("A")
        sub_b = extract_sub("B")
        sub_c = extract_sub("C")
        sub_d = extract_sub("D")
        sub_e = extract_sub("E")
        sub_f = extract_sub("F")
        sub_g = extract_sub("G")
        sub_h = extract_sub("H")

        def extract_field(txt: str, label: str) -> str:
            m = re.search(rf"^\-\s*\*\*{re.escape(label)}：\*\*\s*(.+)$", txt, re.M)
            return m.group(1).strip() if m else ""

        seo_title = extract_field(sub_a, "Title 候选").replace("{{SITE_NAME}}", "找机场")
        seo_h1 = extract_field(sub_a, "H1 候选")
        seo_desc = extract_field(sub_a, "Meta Description 候选")
        search_intent = extract_field(sub_a, "核心搜索意图")
        info_gain = extract_field(sub_a, "信息增量")

        # Parse GEO fact table in C
        fact_map = {}
        for l in sub_c.splitlines():
            if l.startswith("|") and not l.startswith("| 事实 ID") and not l.startswith("|---"):
                cols = [c.strip() for c in l.strip("|").split("|")]
                if len(cols) >= 4:
                    fid = cols[0].strip("`")
                    rel = cols[1]
                    val = cols[2]
                    st = cols[3]
                    fact_map[fid] = {"factId": fid, "relation": rel, "value": val, "status": st}
                    facts.append({
                        "factId": fid,
                        "entityId": brand_id,
                        "entityType": "brand",
                        "relation": rel,
                        "value": val,
                        "status": st,
                        "sourceId": "src-v22",
                        "sourceLines": f"{start_line+1}-{stop_line}",
                    })

        # Registration link & offer in H and C
        entry_fact = fact_map.get(f"{brand_id}-entry", {})
        offer_fact = fact_map.get(f"{brand_id}-offer", {})
        perf_fact = fact_map.get(f"{brand_id}-performance", {})
        avail_fact = fact_map.get(f"{brand_id}-availability", {})
        limits_fact = fact_map.get(f"{brand_id}-limits", {})
        network_fact = fact_map.get(f"{brand_id}-network", {})
        client_fact = fact_map.get(f"{brand_id}-client", {})
        compare_fact = fact_map.get(f"{brand_id}-compare", {})

        reg_urls = re.findall(r"\*\*注册链接[^*]*：\*\*\s*`?([^\s`\n]+)`?", sec_text)
        raw_entry_val = entry_fact.get("value", "")
        entry_urls_c = re.findall(r"https?://[^\s`）)]+", raw_entry_val)
        primary_reg_url = None
        if reg_urls:
            cand = reg_urls[0].strip("`")
            if cand.startswith("https://https://"):
                # Kuaili double https known bug in Appendix A
                cand_fixed = "https://" + cand[len("https://https://"):]
                primary_reg_url = cand_fixed
            elif cand.startswith("http"):
                primary_reg_url = cand
        elif entry_urls_c:
            primary_reg_url = entry_urls_c[0]

        # Extract coupon code
        coupon_code = None
        m_cp = re.search(r"优惠码[：:\s]*`?([A-Za-z0-9_-]{2,20})`?", sub_c + "\n" + sub_h)
        if not m_cp:
            m_cp = re.search(r"邀请码[：:\s]*`?([A-Za-z0-9_-]{2,20})`?", sub_c + "\n" + sub_h)
        if m_cp and m_cp.group(1) not in ("未知", "无", "待核实"):
            coupon_code = m_cp.group(1)

        # Founded year
        m_yr = re.search(r"(20\d{2})\s*年运营", sub_c + "\n" + sub_h)
        founded_year = int(m_yr.group(1)) if m_yr else None

        # Historical status
        is_historical = brand_id in {"yuzoucloud", "lingdongcloud", "wavenet", "edgenova"} or "历史档案" in idx_meta.get("researchFocus", "")

        # Extract keywords from D
        kw_count_brand = 0
        for l in sub_d.splitlines():
            if l.startswith("|") and not l.startswith("| 搜索意图") and not l.startswith("|---"):
                cols = [c.strip() for c in l.strip("|").split("|")]
                if len(cols) >= 3:
                    intent_k = cols[0]
                    kws = [k.strip() for k in re.split(r"[、，,]", cols[1]) if k.strip()]
                    anchor = cols[2].strip("`")
                    for kw in kws:
                        kw_count_brand += 1
                        brand_keywords.append({
                            "keyword": kw,
                            "source": "brand-v2.2",
                            "entityId": brand_id,
                            "entityType": "brand",
                            "intent": intent_k,
                            "priority": "P1" if order <= 15 else "P2",
                            "canonicalUrl": canonical_url,
                            "sectionAnchor": anchor if anchor.startswith("#") else "",
                            "searchVolume": None,
                            "difficulty": None,
                            "status": "mapped",
                        })

        # Extract Q&A from F
        qa_matches = re.findall(r"\*\*Q(\d+)\.\s*(.+?)\*\*\s*\n([^\n]+(?:\n(?!\*\*Q|\n###).*)*)", sub_f)
        for q_num, q_text, a_text in qa_matches:
            brand_questions.append({
                "questionId": f"q-{brand_id}-{q_num}",
                "entityId": brand_id,
                "category": "brand",
                "question": q_text.strip(),
                "answer": a_text.strip(),
                "canonicalUrl": canonical_url,
                "sourceId": "src-v22",
                "status": "reviewed",
            })

        # Extract all price table rows containing ¥ or $ or 免费 from entire brand section
        # Keep exact raw row order and count!
        seen_plans_for_brand = {}
        brand_plan_ids = []
        in_table = False
        table_headers = []
        for rel_i, l in enumerate(sec_lines):
            abs_line = start_line + rel_i + 1
            if l.startswith("|") and "---" not in l:
                cols = [c.strip() for c in l.strip("|").split("|")]
                if not ("¥" in l or "$" in l) and any(h in l for h in ["套餐名称", "周期", "价格", "计费方式"]):
                    table_headers = cols
                    in_table = True
                    continue
                # Check if row has price symbol ¥ or $
                if ("¥" in l or "$" in l) and len(cols) >= 3:
                    raw_price_rows.append({
                        "brandId": brand_id,
                        "brandName": b_name,
                        "line": abs_line,
                        "raw": l,
                        "cols": cols,
                    })
                    # Parse normalized plan
                    p_name = cols[0]
                    cycle_raw = ""
                    price_raw = ""
                    traffic_raw = ""
                    reset_raw = ""
                    notes_raw = ""
                    if len(cols) >= 5:
                        cycle_raw = cols[1]
                        price_raw = cols[2]
                        traffic_raw = cols[3]
                        reset_raw = cols[4]
                        if len(cols) > 5:
                            notes_raw = " | ".join(cols[5:])
                    elif len(cols) == 4:
                        if any(sym in cols[1] for sym in ["¥", "$"]):
                            price_raw, traffic_raw, reset_raw = cols[1], cols[2], cols[3]
                        elif any(sym in cols[2] for sym in ["¥", "$"]):
                            cycle_raw, price_raw = cols[1], cols[2]
                            # Guard against 浪网 missing-traffic rows where col[3] is "每月"
                            if cols[3].strip() in ("每月", "一次性", "每年", "每日"):
                                traffic_raw = ""
                                reset_raw = cols[3]
                            else:
                                traffic_raw = cols[3]
                        else:
                            cycle_raw, price_raw, traffic_raw = cols[1], cols[2], cols[3]
                    elif len(cols) == 3:
                        price_raw, traffic_raw = cols[1], cols[2]

                    price_val, currency = parse_price_value(price_raw)
                    traffic_gb, traffic_note = parse_traffic_gb(traffic_raw)
                    b_cycle = classify_billing_cycle(cycle_raw, price_raw, f"{traffic_raw} {reset_raw}", p_name)

                    # Determine traffic reset period
                    if "一次性" in f"{reset_raw} {cycle_raw} {p_name}" or "不限时" in f"{reset_raw} {p_name}" or "永久" in f"{reset_raw} {p_name}":
                        t_period = "one-time"
                    elif "每日" in f"{reset_raw} {traffic_raw}" or "每天" in f"{reset_raw} {traffic_raw}":
                        t_period = "daily"
                    elif "全年" in f"{reset_raw} {traffic_raw}" or "365天" in f"{reset_raw} {traffic_raw}" or "年度" in f"{reset_raw} {traffic_raw}":
                        t_period = "annual-pool"
                    elif "每月" in f"{reset_raw} {traffic_raw}" or "/月" in traffic_raw:
                        t_period = "monthly"
                    elif b_cycle in ("monthly", "quarterly", "semi-annual", "yearly"):
                        t_period = "monthly" if "每月" in reset_raw else "unknown"
                    else:
                        t_period = "unknown"

                    dedup_key = f"{brand_id}::{p_name}::{b_cycle}::{price_val}::{traffic_gb}"
                    if dedup_key not in seen_plans_for_brand:
                        plan_id = f"{brand_id}-p{len(brand_plan_ids)+1:02d}"
                        seen_plans_for_brand[dedup_key] = plan_id
                        brand_plan_ids.append(plan_id)

                        # Compute derived metrics only when valid
                        monthly_equiv = None
                        nominal_per_gb = None
                        if price_val is not None:
                            if b_cycle == "monthly":
                                monthly_equiv = round(price_val, 2)
                                if traffic_gb and traffic_gb > 0 and t_period == "monthly":
                                    nominal_per_gb = round(price_val / traffic_gb, 3)
                            elif b_cycle == "quarterly":
                                monthly_equiv = round(price_val / 3, 2)
                                if traffic_gb and traffic_gb > 0 and t_period == "monthly":
                                    nominal_per_gb = round(price_val / (traffic_gb * 3), 3)
                            elif b_cycle == "semi-annual":
                                monthly_equiv = round(price_val / 6, 2)
                                if traffic_gb and traffic_gb > 0 and t_period == "monthly":
                                    nominal_per_gb = round(price_val / (traffic_gb * 6), 3)
                            elif b_cycle == "yearly":
                                monthly_equiv = round(price_val / 12, 2)
                                if traffic_gb and traffic_gb > 0:
                                    if t_period == "monthly":
                                        nominal_per_gb = round(price_val / (traffic_gb * 12), 3)
                                    elif t_period == "annual-pool":
                                        nominal_per_gb = round(price_val / traffic_gb, 3)
                            elif b_cycle == "biennial":
                                monthly_equiv = round(price_val / 24, 2)
                            elif b_cycle == "triennial":
                                monthly_equiv = round(price_val / 36, 2)
                            elif b_cycle == "one-time":
                                if traffic_gb and traffic_gb > 0:
                                    nominal_per_gb = round(price_val / traffic_gb, 3)

                        plans.append({
                            "planId": plan_id,
                            "brandId": brand_id,
                            "brandName": b_name,
                            "name": p_name,
                            "billingCycle": b_cycle,
                            "billingCycleRaw": cycle_raw or None,
                            "price": price_val,
                            "priceRaw": price_raw,
                            "currency": currency,
                            "monthlyEquivalent": monthly_equiv,
                            "trafficGB": traffic_gb,
                            "trafficRaw": traffic_raw,
                            "trafficResetPeriod": t_period,
                            "resetRaw": reset_raw or None,
                            "nominalCostPerGB": nominal_per_gb,
                            "saleStatus": "historical" if (is_historical or "限量" in p_name or "历史" in f"{p_name}{notes_raw}") else "unverified",
                            "dataStatus": "historical" if is_historical else "user_supplied",
                            "sourceId": "src-v22",
                            "sourceLine": abs_line,
                            "notes": notes_raw or None,
                        })

        # Affiliate link record
        aff_status = "missing"
        if primary_reg_url:
            if is_historical:
                aff_status = "historical"
            elif order <= 15 or primary_reg_url.startswith("https://"):
                aff_status = "unverified_original"
        affiliate_links.append({
            "brandId": brand_id,
            "brandName": b_name,
            "displayOrder": order,
            "isRecommended": order <= 15,
            "url": primary_reg_url,
            "rawUrls": reg_urls if reg_urls else entry_urls_c,
            "couponCode": coupon_code,
            "status": aff_status,
            "disclosure": "含推广链接，通过链接注册可能为本站带来佣金。",
            "rel": "nofollow sponsored noopener",
        })

        # Parse regional coverage & protocols from network text
        net_text = network_fact.get("value", "") + "\n" + sub_h
        protocols = []
        for proto in ["VLESS", "VMess", "Trojan", "Shadowsocks", "Hysteria 2", "Hysteria2", "AnyTLS"]:
            if proto.lower() in net_text.lower():
                norm_p = "Hysteria 2" if proto.lower() in ("hysteria 2", "hysteria2") else proto
                if norm_p not in protocols:
                    protocols.append(norm_p)
        routes = []
        for rt in ["IEPL", "IPLC", "BGP", "中转", "直连", "专线"]:
            if rt in net_text:
                routes.append(rt)

        # Client conditions
        cl_text = client_fact.get("value", "") + "\n" + sub_h
        has_custom_client = any(k in cl_text for k in ["自研客户端", "专属客户端", "定制客户端", "独立客户端"])
        has_third_party = any(k in cl_text for k in ["Clash", "Shadowrocket", "Sing-box", "sing-box", "v2ray", "第三方订阅"])

        brands.append({
            "brandId": brand_id,
            "slug": idx_meta.get("slug", brand_id),
            "name": b_name,
            "displayOrder": order,
            "isPrimary": order == 1,
            "isCommercialRecommended": order <= 15,
            "tier": b_tier,
            "canonicalUrl": canonical_url,
            "foundedYear": founded_year,
            "researchFocus": idx_meta.get("researchFocus", ""),
            "seo": {
                "title": seo_title,
                "h1": seo_h1,
                "description": seo_desc,
                "searchIntent": search_intent,
                "infoGain": info_gain,
            },
            "summary": sub_b,
            "protocols": protocols,
            "routes": routes,
            "hasCustomClient": has_custom_client,
            "supportsThirdPartySub": has_third_party if "仅专属" not in cl_text else False,
            "clientSummary": client_fact.get("value", ""),
            "networkSummary": network_fact.get("value", ""),
            "limitsSummary": limits_fact.get("value", ""),
            "performanceTextLog": perf_fact.get("value", ""),
            "availabilityVendorClaim": avail_fact.get("value", ""),
            "compareTargets": compare_fact.get("value", ""),
            "offerSummary": offer_fact.get("value", ""),
            "couponCode": coupon_code,
            "registrationUrl": primary_reg_url,
            "planIds": brand_plan_ids,
            "isHistorical": is_historical,
            "dataStatus": "historical" if is_historical else "user_supplied",
            "verificationStatus": "unverified",
            "sourceId": "src-v22",
            "sourceLines": f"{start_line+1}-{stop_line}",
            "rawArchiveSection": sub_h,
            "keywordCount": kw_count_brand,
            "questionCount": len(qa_matches),
        })

    return {
        "brands": brands,
        "plans": plans,
        "rawPriceRows": raw_price_rows,
        "keywords": brand_keywords,
        "questions": brand_questions,
        "facts": facts,
        "affiliateLinks": affiliate_links,
    }


def parse_clients_v20():
    path = SRC_DOCS / "通用机场代理客户端大全与SEO_GEO_AEO知识库_V2.0.txt"
    text = path.read_text(encoding="utf-8")
    blocks = re.split(r"\n=+\n04\.\d{2}｜", text)[1:]
    clients = []
    keywords = []
    questions = []

    for idx, blk in enumerate(blocks, start=1):
        lines = blk.splitlines()
        name = lines[0].strip()
        body = "\n".join(lines[1:])

        def field(lbl):
            m = re.search(rf"^{re.escape(lbl)}：(.+)$", body, re.M)
            return m.group(1).strip() if m else ""

        cid = field("客户端ID") or slugify(name)
        platforms = [p.strip() for p in re.split(r"[、，,]", field("平台范围")) if p.strip()]
        official_url = field("官方项目/产品入口")
        checked = field("资料检查")
        facts_desc = field("功能事实与更新")
        focus = field("独立研究方向")
        intro = field("Answer-First介绍")
        title = field("SEO Title")
        h1 = field("H1")
        desc = field("Meta Description")
        canonical = field("建议Canonical路径").split("（")[0].strip()
        kws_raw = field("搜索关键词（12组候选）")
        kws = [k.strip() for k in re.split(r"[；;、]", kws_raw) if k.strip()]

        for kw in kws:
            keywords.append({
                "keyword": kw,
                "source": "clients-v2.0",
                "entityId": cid,
                "entityType": "client",
                "intent": field("搜索意图"),
                "priority": "P3",
                "canonicalUrl": "/clients/",
                "sectionAnchor": f"#{cid}",
                "searchVolume": None,
                "difficulty": None,
                "status": "mapped",
            })

        qa_pairs = re.findall(r"AEO问答[一二三]：(.+?)\n答：(.+)", body)
        for qi, (qt, at) in enumerate(qa_pairs, start=1):
            questions.append({
                "questionId": f"q-client-{cid}-{qi}",
                "entityId": cid,
                "category": "client",
                "question": qt.strip(),
                "answer": at.strip(),
                "canonicalUrl": "/clients/",
                "sourceId": "src-clients-v2",
                "status": "reviewed",
            })

        # Extract core / protocol mentions
        cores = []
        for c_name in ["Mihomo", "ClashMeta", "Clash Meta", "Xray", "sing-box", "Shadowsocks", "Trojan"]:
            if c_name.lower() in (facts_desc + focus).lower():
                cores.append("Mihomo" if "clash" in c_name.lower() else c_name)
        cores = list(dict.fromkeys(cores))

        # Normalize platform buckets
        plat_norm = []
        for p in platforms:
            pl = p.lower()
            if "windows" in pl and "Windows" not in plat_norm:
                plat_norm.append("Windows")
            elif "android" in pl and "Android" not in plat_norm:
                plat_norm.append("Android")
            elif ("ios" in pl or "ipad" in pl) and "iOS/iPadOS" not in plat_norm:
                plat_norm.append("iOS/iPadOS")
            elif "mac" in pl and "macOS" not in plat_norm:
                plat_norm.append("macOS")
            elif "linux" in pl and "Linux" not in plat_norm:
                plat_norm.append("Linux")
            elif ("openwrt" in pl or "路由" in pl) and "OpenWrt" not in plat_norm:
                plat_norm.append("OpenWrt")

        clients.append({
            "clientId": cid,
            "order": idx,
            "name": name,
            "platforms": plat_norm or platforms,
            "platformRaw": field("平台范围"),
            "officialUrl": official_url,
            "checkedInfo": checked,
            "facts": facts_desc,
            "researchFocus": focus,
            "intro": intro,
            "cores": cores,
            "seo": {"title": title, "h1": h1, "description": desc},
            "canonicalCandidate": canonical,
            "canonicalUrl": "/clients/clash-verge-rev/" if cid == "clash-verge-rev" else f"/clients/#{cid}",
            "keywordCount": len(kws),
            "questionCount": len(qa_pairs),
            "sourceId": "src-clients-v2",
        })

    return clients, keywords, questions


def parse_ai_tools_v10():
    path = SRC_DOCS / "通用AI工具大全与SEO_GEO_AEO知识库_V1.0.txt"
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"\n===== (AI-\d{3})｜(.+?) =====\n", text)
    tools = []
    keywords = []
    questions = []

    # parts[0] is header, then triplets (code, name, body)
    for i in range(1, len(parts), 3):
        code = parts[i].strip()
        name = parts[i + 1].strip()
        body = parts[i + 2]

        def field(lbl):
            m = re.search(rf"^{re.escape(lbl)}：(.+)$", body, re.M)
            return m.group(1).strip() if m else ""

        eid = field("实体ID") or f"ai-{slugify(name)}"
        cat = field("分类")
        provider = field("提供方")
        entry = field("入口")
        status_raw = field("状态")
        sources_raw = field("来源")
        title = field("Title")
        h1 = field("H1")
        desc = field("Description")
        canon = field("规范URL建议")
        kws_raw = field("关键词候选（12组）")
        kws = [k.strip() for k in re.split(r"[、，,;；]", kws_raw) if k.strip()]

        m_intro = re.search(r"B｜Answer-First原创介绍\n(.+?)\nC｜", body, re.S)
        intro = m_intro.group(1).strip() if m_intro else ""

        m_limit = re.search(r"实际限制：(.+)", body)
        limits = m_limit.group(1).strip() if m_limit else ""

        m_task = re.search(r"主要研究任务：(.+)", body)
        task = m_task.group(1).strip() if m_task else ""

        for kw in kws:
            keywords.append({
                "keyword": kw,
                "source": "ai-tools-v1.0",
                "entityId": eid,
                "entityType": "ai-tool",
                "intent": "AI工具研究",
                "priority": "P4",
                "canonicalUrl": "/ai/",
                "sectionAnchor": f"#{eid}",
                "searchVolume": None,
                "difficulty": None,
                "status": "mapped",
            })

        qa_pairs = re.findall(r"Q(\d+)：(.+?)\nA：(.+)", body)
        for qn, qt, at in qa_pairs:
            questions.append({
                "questionId": f"q-ai-{eid}-{qn}",
                "entityId": eid,
                "category": "ai-tool",
                "question": qt.strip(),
                "answer": at.strip(),
                "canonicalUrl": "/ai/",
                "sourceId": "src-ai-v1",
                "status": "reviewed",
            })

        is_hist = "历史" in name or "历史" in status_raw or "停止" in status_raw
        tools.append({
            "toolId": eid,
            "code": code,
            "name": name,
            "category": cat,
            "provider": provider,
            "officialUrl": entry,
            "statusText": status_raw,
            "isHistorical": is_hist,
            "sources": [s.strip() for s in sources_raw.split(";") if s.strip()],
            "intro": intro,
            "researchTask": task,
            "limitations": limits,
            "seo": {"title": title, "h1": h1, "description": desc},
            "canonicalCandidate": canon,
            "canonicalUrl": f"/ai/#{eid}",
            "keywordCount": len(kws),
            "questionCount": len(qa_pairs),
            "sourceId": "src-ai-v1",
        })

    return tools, keywords, questions


def parse_free_resources_v10():
    path = SRC_DOCS / "通用免费资源分享大全与SEO_GEO_AEO知识库_V1.0.txt"
    text = path.read_text(encoding="utf-8")
    parts = re.split(r"\n### (FR-\d{3})｜(.+?)\n", text)
    resources = []
    keywords = []
    questions = []

    for i in range(1, len(parts), 3):
        code = parts[i].strip()
        name = parts[i + 1].strip()
        body = parts[i + 2]

        m_meta = re.search(r"资源ID：([^；]+)；提供方：([^；]+)；所属分类：([^；]+)；访问平台：([^\n]+)", body)
        rid = m_meta.group(1).strip() if m_meta else f"fr-{slugify(name)}"
        provider = m_meta.group(2).strip() if m_meta else ""
        cat = m_meta.group(3).strip() if m_meta else ""
        platform = m_meta.group(4).strip("。") if m_meta else ""

        def field(lbl):
            m = re.search(rf"^{re.escape(lbl)}：(.+)$", body, re.M)
            return m.group(1).strip() if m else ""

        official_url = field("官方入口")
        source_url = field("来源或待核验入口")
        verify_info = field("资料核验状态")
        free_type = field("免费类型")
        intro = field("Answer-First介绍")
        limits = field("使用条件与限制")
        title = field("SEO Title候选")
        h1 = field("H1候选")
        desc = field("Meta Description候选")
        kws_raw = field("SEO候选词（不代表实际搜索量）")
        kws = [k.strip() for k in re.split(r"[；;、]", kws_raw) if k.strip()]
        canon_cand = field("URL候选").split("；")[0].strip()

        for kw in kws:
            keywords.append({
                "keyword": kw,
                "source": "free-resources-v1.0",
                "entityId": rid,
                "entityType": "free-resource",
                "intent": "免费资源",
                "priority": "P4",
                "canonicalUrl": "/resources/",
                "sectionAnchor": f"#{rid}",
                "searchVolume": None,
                "difficulty": None,
                "status": "mapped",
            })

        qa_pairs = re.findall(r"AEO Q(\d+)：(.+?)\nA\d+：(.+)", body)
        for qn, qt, at in qa_pairs:
            questions.append({
                "questionId": f"q-fr-{rid}-{qn}",
                "entityId": rid,
                "category": "free-resource",
                "question": qt.strip(),
                "answer": at.strip(),
                "canonicalUrl": "/resources/",
                "sourceId": "src-free-v1",
                "status": "reviewed",
            })

        resources.append({
            "resourceId": rid,
            "code": code,
            "name": name,
            "provider": provider,
            "category": cat,
            "platform": platform,
            "officialUrl": official_url,
            "sourceUrl": source_url,
            "verifyStatus": verify_info,
            "freeType": free_type,
            "intro": intro,
            "limitations": limits,
            "seo": {"title": title, "h1": h1, "description": desc},
            "canonicalCandidate": canon_cand,
            "canonicalUrl": f"/resources/#{rid}",
            "keywordCount": len(kws),
            "questionCount": len(qa_pairs),
            "sourceId": "src-free-v1",
        })

    return resources, keywords, questions


def parse_short_drama_v10():
    path = SRC_DOCS / "通用AI短剧与AI漫剧制作大全及SEO_GEO_AEO知识库 V1.0.txt"
    text = path.read_text(encoding="utf-8")

    # Extract 40 tools from section 03 (before 04｜AI短剧、AI漫剧与相邻概念)
    sec03_end = text.find("\n04｜AI短剧、AI漫剧与相邻概念")
    sec03_text = text[:sec03_end]
    blocks = re.split(r"\n=+\n(SD-\d{3})｜(.+?)\n=+\n", sec03_text)

    tools = []
    keywords = []
    questions = []

    cat_to_route = {
        "剧本策划与故事开发": "/ai/short-drama/script/",
        "角色设计与分镜图像": "/ai/short-drama/image/",
        "视频生成模型与创作平台": "/ai/short-drama/video/",
        "一站式创作与短剧工作室": "/ai/short-drama/studio/",
        "配音、音乐与音频制作": "/ai/short-drama/audio/",
        "剪辑、字幕与画质交付": "/ai/short-drama/editing/",
    }

    for i in range(1, len(blocks), 3):
        code = blocks[i].strip()
        name = blocks[i + 1].strip()
        body = blocks[i + 2]

        def field(lbl):
            m = re.search(rf"^{re.escape(lbl)}：(.+)$", body, re.M)
            return m.group(1).strip() if m else ""

        raw_eid = field("实体ID").split("（")[0].strip()
        m_cat = re.search(r"分类：([^；\n]+)；产品类型：([^\n]+)", body)
        cat = m_cat.group(1).strip() if m_cat else ""
        ptype = m_cat.group(2).strip() if m_cat else ""
        official_url = field("官方或候选入口")
        status_line = field("资料状态")
        core_role = field("核心定位")
        title = field("SEO Title候选")
        h1 = field("H1候选")
        desc = field("Meta Description候选")
        canon_cand = field("规范URL候选").split("；")[0].strip()
        kws_raw = field("关键词候选（12组）")
        kws = [k.strip() for k in re.split(r"[；;、]", kws_raw) if k.strip()]
        task = field("原创教程与测试任务")
        limits = field("使用条件与限制")
        compares = field("比较对象")

        route = cat_to_route.get(cat, "/ai/short-drama/")

        for kw in kws:
            keywords.append({
                "keyword": kw,
                "source": "short-drama-v1.0",
                "entityId": raw_eid,
                "entityType": "short-drama-tool",
                "intent": "AI短剧制作",
                "priority": "P2",
                "canonicalUrl": route,
                "sectionAnchor": f"#{raw_eid}",
                "searchVolume": None,
                "difficulty": None,
                "status": "mapped",
            })

        qa_pairs = re.findall(r"AEO Q(\d+)：(.+?)\nA\d+：(.+)", body)
        for qn, qt, at in qa_pairs:
            questions.append({
                "questionId": f"q-sd-{raw_eid}-{qn}",
                "entityId": raw_eid,
                "category": "short-drama-tool",
                "question": qt.strip(),
                "answer": at.strip(),
                "canonicalUrl": route,
                "sourceId": "src-sd-v1",
                "status": "reviewed",
            })

        src_status = "candidate"
        if status_line.startswith("正文"):
            src_status = "official_body"
        elif status_line.startswith("入口"):
            src_status = "official_entry"

        tools.append({
            "toolId": raw_eid,
            "code": code,
            "name": name,
            "category": cat,
            "categoryRoute": route,
            "productType": ptype,
            "officialUrl": official_url,
            "statusText": status_line,
            "sourceStatus": src_status,
            "testStatus": "not_tested",
            "shortDramaRole": core_role,
            "tutorialTask": task,
            "limitations": limits,
            "compareTargets": compares,
            "seo": {"title": title, "h1": h1, "description": desc},
            "canonicalCandidate": canon_cand,
            "canonicalUrl": f"{route}#{raw_eid}",
            "keywordCount": len(kws),
            "questionCount": len(qa_pairs),
            "sourceId": "src-sd-v1",
        })

    # Topic-level 20 QAs from section 15
    sec15 = text[text.find("\n15｜专题级AEO问答"):]
    topic_qas = []
    for qn, qt, at in re.findall(r"Q(\d+)\s+(.+?)\s*A：(.+)", sec15):
        topic_qas.append({
            "questionId": f"q-sd-topic-{qn}",
            "entityId": "short-drama-hub",
            "category": "short-drama-topic",
            "question": qt.strip(),
            "answer": at.strip(),
            "canonicalUrl": "/ai/short-drama/",
            "sourceId": "src-sd-v1",
            "status": "reviewed",
        })

    return tools, keywords, questions, topic_qas


def build_cross_library_dedup(ai_tools, free_resources, sd_tools):
    """
    Deduplicate identical products across AI Tools (45), Free Resources (48), and AI Short Drama (40)
    without falsely merging distinct products (e.g. 即梦 vs Seedance, Flow vs Veo, 剪映 vs CapCut).
    """
    # Exact canonical product mapping across libraries
    known_same_product = {
        # short-drama -> existing ai-tool / free-resource
        "sd-chatgpt": {"primaryId": "ai-chatgpt", "primaryUrl": "/ai/#ai-chatgpt", "alsoInFree": "chatgpt-free"},
        "sd-claude": {"primaryId": "ai-claude", "primaryUrl": "/ai/#ai-claude", "alsoInFree": "claude-free"},
        "sd-gemini": {"primaryId": "ai-gemini", "primaryUrl": "/ai/#ai-gemini", "alsoInFree": "gemini-free"},
        "sd-deepseek": {"primaryId": "ai-deepseek", "primaryUrl": "/ai/#ai-deepseek"},
        "sd-kimi": {"primaryId": "ai-kimi", "primaryUrl": "/ai/#ai-kimi"},
        "sd-doubao": {"primaryId": "ai-doubao", "primaryUrl": "/ai/#ai-doubao"},
        "sd-midjourney": {"primaryId": "ai-midjourney", "primaryUrl": "/ai/#ai-midjourney"},
        "sd-chatgpt-image": {"primaryId": "ai-chatgpt-image", "primaryUrl": "/ai/#ai-chatgpt-image"},
        "sd-adobe-firefly": {"primaryId": "ai-adobe-firefly", "primaryUrl": "/ai/#ai-adobe-firefly"},
        "sd-canva": {"primaryId": "ai-canva", "primaryUrl": "/ai/#ai-canva"},
        "sd-flux": {"primaryId": "ai-flux", "primaryUrl": "/ai/#ai-flux"},
        "sd-kling": {"primaryId": "ai-kling", "primaryUrl": "/ai/#ai-kling"},
        "sd-runway": {"primaryId": "ai-runway", "primaryUrl": "/ai/#ai-runway"},
        "sd-google-flow-veo": {"primaryId": "ai-google-flow", "primaryUrl": "/ai/#ai-google-flow", "note": "Flow工作台与Veo模型分立建模，复用主入口"},
        "sd-jimeng-studio": {"primaryId": "ai-jimeng", "primaryUrl": "/ai/#ai-jimeng", "note": "即梦工作室与Seedance模型独立建模"},
        "sd-elevenlabs": {"primaryId": "ai-elevenlabs", "primaryUrl": "/ai/#ai-elevenlabs"},
        "sd-suno": {"primaryId": "ai-suno", "primaryUrl": "/ai/#ai-suno"},
        "sd-udio": {"primaryId": "ai-udio", "primaryUrl": "/ai/#ai-udio"},
        "sd-audacity": {"primaryId": "audacity", "primaryUrl": "/resources/#audacity"},
    }

    free_to_ai = {
        "chatgpt-free": "ai-chatgpt",
        "claude-free": "ai-claude",
        "gemini-free": "ai-gemini",
        "perplexity-free": "ai-perplexity",
        "ollama": "ai-ollama",
        "lm-studio": "ai-lm-studio",
        "cloudflare-pages": "cloudflare-pages",
    }

    # Check actual AI tool IDs
    ai_ids = {t["toolId"] for t in ai_tools}
    fr_ids = {r["resourceId"] for r in free_resources}

    mappings = []
    for sd in sd_tools:
        sid = sd["toolId"]
        # Match by normalized name or explicit map
        matched_ai = None
        for t in ai_tools:
            if sid.replace("sd-", "ai-") == t["toolId"] or sd["name"].split()[0].lower() == t["name"].split("（")[0].lower():
                matched_ai = t["toolId"]
                break
        matched_fr = None
        for r in free_resources:
            if sid.replace("sd-", "") == r["resourceId"] or sd["name"].lower() == r["name"].lower():
                matched_fr = r["resourceId"]
                break

        explicit = known_same_product.get(sid)
        primary_id = explicit["primaryId"] if explicit else (matched_ai or matched_fr or sid)
        primary_url = explicit["primaryUrl"] if explicit else (f"/ai/#{matched_ai}" if matched_ai else (f"/resources/#{matched_fr}" if matched_fr else sd["canonicalUrl"]))

        sd["existingEntityId"] = primary_id if primary_id != sid else None
        sd["primaryCanonicalUrl"] = primary_url
        mappings.append({
            "entityId": primary_id,
            "shortDramaId": sid,
            "name": sd["name"],
            "matchedAiToolId": matched_ai or (explicit["primaryId"] if explicit and explicit["primaryId"].startswith("ai-") else None),
            "matchedFreeResourceId": matched_fr or (explicit.get("alsoInFree") if explicit else None),
            "primaryUrl": primary_url,
            "distinctBoundaryNote": explicit.get("note") if explicit else None,
        })

    for fr in free_resources:
        rid = fr["resourceId"]
        for t in ai_tools:
            if rid in (t["toolId"].replace("ai-", ""), f"{t['toolId'].replace('ai-', '')}-free"):
                fr["linkedAiToolId"] = t["toolId"]
                break
        if rid in free_to_ai and free_to_ai[rid] in ai_ids:
            fr["linkedAiToolId"] = free_to_ai[rid]

    unique_entities = set()
    for t in ai_tools:
        unique_entities.add(t["toolId"])
    for r in free_resources:
        unique_entities.add(r.get("linkedAiToolId") or r["resourceId"])
    for sd in sd_tools:
        unique_entities.add(sd.get("existingEntityId") or sd["toolId"])

    return mappings, len(unique_entities)


def archive_evidence_assets(brands):
    brand_by_name = {b["name"].replace(" ", ""): b["brandId"] for b in brands}
    brand_by_name["微风"] = "breezenet"
    brand_by_name["小明Cloud"] = "xiaoming-cloud"

    manifest = json.loads((SRC_SPEEDTEST / "speedtest-manifest.json").read_text(encoding="utf-8"))
    evidence_records = []

    # 1. Copy 16 speedtest PNGs
    for item in manifest["assets"]:
        src_file = SRC_SPEEDTEST / item["file"]
        b_name_clean = item["brand"].replace(" ", "")
        bid = brand_by_name.get(b_name_clean, slugify(item["brand"]))
        dst_name = f"speedtest-2026-08-11-{bid}.png"
        dst_file = PUBLIC_EVIDENCE_DIR / dst_name
        shutil.copy2(src_file, dst_file)

        evidence_records.append({
            "evidenceId": f"ev-st-{bid}-20260811",
            "brandId": bid,
            "brandName": item["brand"],
            "type": "speedtest-screenshot",
            "title": f"{item['brand']} 2026-08-11 节点测速截图",
            "file": f"/evidence/{dst_name}",
            "originalFilename": item["file"],
            "observedAt": item["testedAt"],
            "timezone": "Asia/Shanghai",
            "protocolDisplayed": item["protocolDisplayed"],
            "toolFamily": item["toolFamily"],
            "dateConfidence": item["dateConfidence"],
            "dataStatus": "measured",
            "sourceType": "user_supplied",
            "reviewStatus": "review-required",
            "limitations": manifest["commonLimitations"] + ([item["reviewNote"]] if "reviewNote" in item else []),
            "caption": f"测试时间：{item['testedAt'].replace('T', ' ').replace('+08:00', '')}（CST）。本图记录当次测试环境下的节点延迟与吞吐结果，仅代表该时间点和测试线路，不代表长期表现或所有用户体验。",
            "altText": f"{item['brand']} 2026-08-11 节点测速截图，包含节点地区、协议、延迟和速度结果。",
            "attributionConfirmed": True,
        })

    # 2. Copy 2 Wuyou (无忧链接) JPGs in the speedtest package (2026-07-18 MiaoKo)
    wuyou_extras = [
        ("无忧链接.jpg", "ev-st-worryfree-20260718-speed", "无忧链接 2026-07-18 节点测速截图", "2026-07-18T21:40:48+08:00", "VLESS", "MiaoKo / 主端 4.3.3 (696) 喵速 4.7.0 [A11-32] 珠海联通 9Gbps 32线程", "worryfree-2026-07-18-speed.jpg"),
        ("无忧链接2.jpg", "ev-st-worryfree-20260718-unlock", "无忧链接 2026-07-18 御三家流媒体测试截图", "2026-07-18T21:47:23+08:00", "VLESS", "MiaoKo / 主端 4.3.3 (696) 喵速 4.7.0 [A11-32] 珠海联通 9Gbps 32线程", "worryfree-2026-07-18-unlock.jpg"),
    ]
    for orig, evid, title, obs, proto, tool, dst_name in wuyou_extras:
        src_file = SRC_SPEEDTEST / orig
        if src_file.exists():
            shutil.copy2(src_file, PUBLIC_EVIDENCE_DIR / dst_name)
            evidence_records.append({
                "evidenceId": evid,
                "brandId": "worryfree",
                "brandName": "无忧链接",
                "type": "speedtest-unlock-screenshot",
                "title": title,
                "file": f"/evidence/{dst_name}",
                "originalFilename": orig,
                "observedAt": obs,
                "timezone": "Asia/Shanghai",
                "protocolDisplayed": proto,
                "toolFamily": tool,
                "dateConfidence": "visible-in-image",
                "dataStatus": "measured",
                "sourceType": "user_supplied",
                "reviewStatus": "review-required",
                "limitations": [
                    "不在 speedtest-manifest.json 的16张列表内，系资料包内附带历史截图",
                    "仅代表 2026-07-18 单次实验性测试快照",
                ],
                "caption": f"测试时间：{obs.replace('T', ' ').replace('+08:00', '')}（CST）。MiaoKo 实验性测试截图，仅代表该次珠海联通 9Gbps 环境快照，不代表长期表现。",
                "altText": f"{title}，含节点地区、协议及测试结果。",
                "attributionConfirmed": True,
            })

    # 3. Copy 5 Guangsuyun unlock/speed JPGs (explicitly mark unsigned brand header / pending attribution confirmation!)
    gsy_files = [
        ("photo_2026-08-19_12-13-01.jpg", "gsy-miaoko-20260819-changsha-ss.jpg", "MiaoKo Shadowsocks 测速与流媒体解锁截图（长沙电信 2Gbps，图面未含品牌标识）", "Shadowsocks", "主端 4.3.3 (697) 喵速 SC-2.3.1 (A-长沙电信@2Gbps) 6线程 62节点"),
        ("photo_2026-08-19_12-13-50.jpg", "gsy-miaoko-20260819-guangxi-ss.jpg", "MiaoKo Shadowsocks 测速与流媒体解锁截图（广西移动 2Gbps，图面未含品牌标识）", "Shadowsocks", "主端 4.3.3 (697) 喵速 SC-2.3.1 (A-广西移动@2Gbps) 6线程 62节点"),
        ("photo_2026-08-19_12-13-58.jpg", "gsy-miaoko-20260819-hebei-ss.jpg", "MiaoKo Shadowsocks 测速与流媒体解锁截图（河北联通 2Gbps，图面未含品牌标识）", "Shadowsocks", "主端 4.3.3 (697) 喵速 SC-2.3.1 (河北联通@2Gbps) 6线程 62节点"),
        ("photo_2026-08-19_12-18-40.jpg", "gsy-miaoko-20260819-zhuhai-unlock.jpg", "MiaoKo Vless/AnyTLS 基础流媒体解锁截图（珠海联通 9Gbps，图面未含品牌标识）", "Vless / AnyTLS", "主端 4.3.3 (696) 喵速 4.7.0 [A14-1] 珠海联通 9Gbps 单线程 70节点"),
        ("photo_2026-08-19_12-20-10.jpg", "gsy-miaoko-20260819-zhuhai-speed.jpg", "MiaoKo Vless 订阅速度截图（珠海联通 9Gbps，图面未含品牌标识）", "Vless", "主端 4.3.3 (696) 喵速 4.7.0 [A14-1] 珠海联通 9Gbps 单线程 70节点"),
    ]
    for orig, dst_name, title, proto, tool in gsy_files:
        src_file = SRC_GSY_IMAGES / orig
        if src_file.exists():
            shutil.copy2(src_file, PUBLIC_EVIDENCE_DIR / dst_name)
            evidence_records.append({
                "evidenceId": f"ev-gsy-unsigned-{dst_name.split('.')[0]}",
                "brandId": "guangsuyun",
                "brandName": "光速云（归属文件夹）",
                "type": "unlock-speed-unsigned",
                "title": title,
                "file": f"/evidence/{dst_name}",
                "originalFilename": orig,
                "observedAt": "2026-08-19",
                "timezone": "Asia/Shanghai",
                "protocolDisplayed": proto,
                "toolFamily": tool,
                "dateConfidence": "folder-timestamp-only",
                "dataStatus": "user_supplied",
                "sourceType": "user_supplied",
                "reviewStatus": "attribution-pending",
                "limitations": [
                    "图面未含品牌文字标识（标题脱敏为 *.*.dev / ^^.com / *.com），仅依据上传目录《光速云测试图解锁图》归档",
                    "图内部分节点显示 OpenAI 仅APP(HK) 或 Gemini 失败 / 送中(CN)，且未标注具体测试日时分",
                    "待核对原始订阅归属后方可作为正式已核验解锁证据，当前仅作待核归属争议素材展示",
                ],
                "caption": f"来自用户提供目录《光速云测试图解锁图》（文件时间 2026-08-19）。图面未包含品牌名称，且与 2026-08-11 测速图及 2026-10-19 文字记录存在协议/节点数差异，标注为“图面未含品牌标识/待核归属”。",
                "altText": f"{title}，含节点延迟、速度或解锁矩阵结果。",
                "attributionConfirmed": False,
            })

    return evidence_records


def main():
    b_data = parse_brands_v22()
    clients, cl_kws, cl_qas = parse_clients_v20()
    ai_tools, ai_kws, ai_qas = parse_ai_tools_v10()
    free_res, fr_kws, fr_qas = parse_free_resources_v10()
    sd_tools, sd_kws, sd_qas, sd_topic_qas = parse_short_drama_v10()

    dedup_map, unique_non_brand_entities = build_cross_library_dedup(ai_tools, free_res, sd_tools)
    evidence_records = archive_evidence_assets(b_data["brands"])

    all_keywords = b_data["keywords"] + cl_kws + ai_kws + fr_kws + sd_kws
    all_questions = b_data["questions"] + cl_qas + ai_qas + fr_qas + sd_qas + sd_topic_qas

    # Save structured JSON files in data/
    (DATA_DIR / "brands.json").write_text(json.dumps(b_data["brands"], ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA_DIR / "plans.json").write_text(json.dumps(b_data["plans"], ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA_DIR / "affiliate-links.json").write_text(json.dumps(b_data["affiliateLinks"], ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA_DIR / "clients.json").write_text(json.dumps(clients, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA_DIR / "ai-tools.json").write_text(json.dumps(ai_tools, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA_DIR / "free-resources.json").write_text(json.dumps(free_res, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA_DIR / "short-drama-tools.json").write_text(json.dumps(sd_tools, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA_DIR / "entity-dedup-map.json").write_text(json.dumps(dedup_map, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA_DIR / "evidence.json").write_text(json.dumps(evidence_records, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA_DIR / "facts.json").write_text(json.dumps(b_data["facts"], ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA_DIR / "questions.json").write_text(json.dumps(all_questions, ensure_ascii=False, indent=2), encoding="utf-8")
    (DATA_DIR / "keywords.json").write_text(json.dumps(all_keywords, ensure_ascii=False, indent=2), encoding="utf-8")

    # Save audit summary JSON
    verified_on_sale = sum(1 for p in b_data["plans"] if p["saleStatus"] == "verified")
    historical_plans = sum(1 for p in b_data["plans"] if p["saleStatus"] == "historical")
    summary = {
        "brandsCount": len(b_data["brands"]),
        "recommendedCount": sum(1 for b in b_data["brands"] if b["isCommercialRecommended"]),
        "otherCount": sum(1 for b in b_data["brands"] if not b["isCommercialRecommended"]),
        "rawPriceRowsCount": len(b_data["rawPriceRows"]),
        "dedupPlansCount": len(b_data["plans"]),
        "historicalPlansCount": historical_plans,
        "verifiedOnSalePlansCount": verified_on_sale,
        "clientsCount": len(clients),
        "aiToolsCount": len(ai_tools),
        "freeResourcesCount": len(free_res),
        "shortDramaToolsCount": len(sd_tools),
        "rawArchivesTotal": len(b_data["brands"]) + len(clients) + len(ai_tools) + len(free_res) + len(sd_tools),
        "dedupEntitiesTotal": len(b_data["brands"]) + len(clients) + unique_non_brand_entities,
        "keywords": {
            "brands": len(b_data["keywords"]),
            "clients": len(cl_kws),
            "aiTools": len(ai_kws),
            "freeResources": len(fr_kws),
            "shortDrama": len(sd_kws),
            "total": len(all_keywords),
        },
        "questions": {
            "brands": len(b_data["questions"]),
            "clients": len(cl_qas),
            "aiTools": len(ai_qas),
            "freeResources": len(fr_qas),
            "shortDramaTools": len(sd_qas),
            "shortDramaTopic": len(sd_topic_qas),
            "total": len(all_questions),
        },
        "evidenceImagesCount": len(evidence_records),
        "factsCount": len(b_data["facts"]),
    }
    (DATA_DIR / "audit-summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(summary, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
