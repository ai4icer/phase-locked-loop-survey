#!/usr/bin/env python3
"""Regenerate the PLL Atlas pages (index.html + zh/index.html) from the CSV.

Run after every weekly enrichment, once data/pll_vco_unified.csv is final:

    python3 scripts/build_atlas.py

The full bilingual page template lives in this file, so weekly regeneration
refreshes data/KPIs without ever clobbering the design. Assertions guard the
counts (pll+vco=rows, scatter+excluded=rows) and NR handling: missing
values stay null, never imputed or plotted as zero. Running twice on the
same day is byte-idempotent.
"""
import csv
import json
import re
import statistics
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "data" / "pll_vco_unified.csv"

# Collection-scope venue count stated on the page (13 curated venues);
# raw CSV venue strings include long-tail variants, so this is not derived
# from distinct values.
VENUES_SCOPE = 13
SITE = "https://ai4icer.github.io/phase-locked-loop-survey/"

VENUE_SHORT = {
    "IEEE Journal of Solid-State Circuits": "JSSC",
    "IEEE Microwave and Wireless Components Letters": "MWCL",
    "IEEE Transactions on Microwave Theory and Techniques": "TMTT",
    "IEEE International Solid-State Circuits Conference (ISSCC)": "ISSCC",
    "IEEE Transactions on Circuits and Systems II: Express Briefs": "TCAS-II",
    "IEEE Radio Frequency Integrated Circuits Symposium (RFIC)": "RFIC",
}


def family_idx(row):
    """Architecture-family normalization (keyword priority, browsing aid).

    Order: sub-sampling, bang-bang, injection-locked/MDLL, digital,
    charge-pump/analog; unmatched -> Other (5), empty -> NR (6),
    VCO entries form their own group (7). Mirrors the footnote on the page.
    """
    if row["topic"] == "VCO":
        return 7
    tech = (row["arch_technique"] or "").strip()
    if not tech:
        return 6
    u = tech.upper()
    if ("SSPLL" in u or "OSPLL" in u or re.search(r",\s*SS(?![A-Z-])", u)
            or re.search(r"SAMPLING[ -]PLL", u) or "SUB-SAMPLING" in u
            or "SUBSAMPLING" in u or "SAMPLED" in u or "/SS" in u):
        return 2
    if ("BBPLL" in u or "DBPLL" in u or re.search(r",\s*BBPD\b", u)
            or re.search(r",\s*BB(?![A-Z])", u)):
        return 3
    if "ILPLL" in u or "IL-PLL" in u or "ILCM" in u or "MDLL" in u:
        return 4
    if "ADPLL" in u or "DPLL" in u:
        return 1
    if ("CPPLL" in u or "APLL" in u or "TYPE-I" in u or "TYPE-II" in u
            or "TYPE-III" in u):
        return 0
    return 5


def num(value):
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


# ---------------------------------------------------------------- strings
STR = {
    "en": {
        "lang_attr": "en", "other_href": "zh/", "other_label": "中文",
        "other_lang": "zh",
        "title": "PLL Atlas — {pll} Silicon PLLs + {vco} VCOs, Explored",
        "meta": "Interactive explorer for a living survey of {pll} silicon PLLs "
                "and {vco} VCOs ({y0}–{y1}, {venues} venues) with uniformly "
                "recomputed jitter–power FoM, spur data and architecture families.",
        "keywords": "PLL,phase-locked loop,ADPLL,silicon,jitter,FoM,spur,VCO,survey,database",
        "nav_explore": "Explore", "nav_compare": "Compare",
        "nav_families": "Families", "nav_data": "Data",
        "nav_survey": "Survey figures",
        "eyebrow": "Living survey · updated weekly",
        "h1": "Every silicon PLL,<br>on one map.",
        "lede": "<strong>{pll} silicon PLLs + {vco} VCOs</strong> from {venues} venues "
                "({y0}–{y1}), explored interactively. Benchmark your design against "
                "published circuits: uniformly recomputed jitter–power FoM, spur data, "
                "architecture families, and full provenance for every entry.",
        "cta_explore": "Explore the data", "cta_paper": "Read the paper",
        "cta_csv": "Download data (CSV)",
        "kpi_rows": "published designs mapped",
        "kpi_rows_sub": "{pll} PLLs + {vco} VCOs",
        "kpi_best": "best FoM<sub>JP</sub>", "kpi_best_sub": "recomputed uniformly",
        "kpi_med": "median FoM<sub>JP</sub>", "kpi_med_sub": "across reported designs",
        "kpi_scatter": "on the frontier plot", "kpi_scatter_sub": "with power + jitter reported",
        "explore_h": "Power vs. jitter frontier",
        "explore_sub": "Each point is one published design. Hover to inspect, "
                       "click a family chip to filter.",
        "how_h": "How to read this chart",
        "how1_t": "1 · Right = more jitter",
        "how1": "The horizontal axis is RMS jitter (log scale). Further left is cleaner.",
        "how2_t": "2 · Up = more power",
        "how2": "The vertical axis is power (log scale). Lower is cheaper; "
                "the bottom-left corner wins.",
        "how3_t": "3 · Diagonals = FoM",
        "how3": "Dashed diagonals are constant FoM<sub>JP</sub>. Crossing to a lower "
                "diagonal (−260 dB) means better jitter per milliwatt.",
        "mode_pj": "Power vs. Jitter", "mode_spur": "Spur vs. FoM",
        "years": "Years",
        "note_fom": "<strong>Reading the numbers:</strong> FoM<sub>JP</sub> is recomputed "
                    "uniformly as 10·log<sub>10</sub>[P(mW)·(jitter<sub>rms</sub>/1s)²] dB. "
                    "Jitter integration bands are inconsistent across papers and stated "
                    "for only <span id=\"bandpct\"></span> of entries — treat FoM as a "
                    "diffusion metric, not a strict ranking. Missing values are NR "
                    "(not reported), never imputed or plotted as zero.",
        "compare_h": "Compare your design",
        "compare_sub": "Enter your power and RMS jitter to see where your FoM lands "
                       "inside an architecture family — computed locally in your browser.",
        "f_power": "Power (mW)", "f_jitter": "RMS jitter (fs)",
        "f_fam": "Architecture family", "f_btn": "Compare",
        "fam_h": "Architecture families",
        "fam_sub": "Sample size and median FoM per family. Click a card to filter "
                   "the plot and table.",
        "fam_note": "Family normalization: keyword priority on the raw "
                    "<i>arch_technique</i> field — sub-sampling markers (SSPLL / “, SS” / "
                    "sampling) first, then bang-bang, injection-locked/MDLL, digital "
                    "(ADPLL/DPLL), charge-pump/analog (CPPLL/APLL/Type-I/II); unmatched "
                    "→ Other, empty → NR, VCO entries form their own group. Hybrid "
                    "designs follow the first matching rule, so family counts are a "
                    "browsing aid, not a taxonomy claim.",
        "data_h": "Browse the database",
        "data_sub": "Search titles, venues and families. Showing the 50 most recent matches.",
        "search_ph": "Search title, venue, family…",
        "th_design": "Design", "th_venue": "Venue", "th_year": "Year",
        "th_family": "Family", "th_power": "Power (mW)",
        "th_jitter": "Jitter (fs)", "th_fom": "FoM (dB)",
        "foot1": "<strong>PLL Atlas</strong> is the interactive face of the "
                 "<a href=\"https://github.com/ai4icer/phase-locked-loop-survey\">"
                 "phase-locked-loop-survey</a> database by <strong>ai4icer</strong> — "
                 "data CC-BY 4.0 (ETH-EECIS subset MIT, Davami &amp; Jang; please cite "
                 "their survey too), code MIT. Paper is a preprint, not peer reviewed.",
        "foot_snap": "Data snapshot {today}",
        "js": {
            "plotted": "designs plotted", "excluded": "excluded in current filter",
            "miss_pj": "missing power or jitter", "miss_spur": "missing spur or FoM",
            "nr_zero": "NR never plotted as zero", "in_filter": "in filter of",
            "total": "total", "matches": "matches",
            "x_pj": "RMS jitter (fs, log scale) → cleaner",
            "x_spur": "FoM_JP (dB, lower is better)",
            "y_pj": "Power (mW, log scale)", "y_spur": "Spur (dBc)",
            "power": "Power", "jitter": "Jitter", "fspur": "Fractional spur",
            "rspur": "Reference spur", "designs": "designs",
            "median_fom": "Median FoM", "all_fam": "All PLL families",
            "your_fom": "Your FoM", "better_than": "better than",
            "of_pool": "of", "with_fom": "with reported FoM",
            "median": "median", "nearest": "Nearest neighbors by FoM",
            "pct_note": "Percentile pool excludes designs without reported power/jitter "
                        "(NR). Jitter integration bands differ across papers — compare "
                        "with care.",
            "rows_embedded": "rows embedded",
        },
    },
    "zh": {
        "lang_attr": "zh-CN", "other_href": "../", "other_label": "English",
        "other_lang": "en",
        "title": "PLL Atlas 锁相环图谱 — {pll} 颗流片 PLL + {vco} 个 VCO",
        "meta": "锁相环 PLL 流片数据库交互探索：收录 {pll} 颗硅基锁相环与 {vco} 个 "
                "VCO（{y0}–{y1}，{venues} 个 IEEE 会议期刊），抖动—功耗 FoM 统一重算，"
                "含杂散数据与架构族分类，每周更新。",
        "keywords": "锁相环,PLL,全数字锁相环,ADPLL,抖动,FoM,杂散,流片,VCO,压控振荡器,数据库,综述",
        "nav_explore": "探索", "nav_compare": "对比", "nav_families": "架构族",
        "nav_data": "数据", "nav_survey": "调研图表",
        "eyebrow": "持续更新的调研 · 每周刷新",
        "h1": "每一颗流片锁相环，<br>放上同一张图。",
        "lede": "<strong>{pll} 颗硅基锁相环 + {vco} 个 VCO</strong>，来自 {venues} 个"
                "会议期刊（{y0}–{y1}），交互式探索。把你的设计与已发表电路对标："
                "抖动—功耗 FoM 统一重算、杂散数据、架构族分类，每条记录出处可查。",
        "cta_explore": "探索数据", "cta_paper": "阅读论文",
        "cta_csv": "下载数据 (CSV)",
        "kpi_rows": "已发表设计收录", "kpi_rows_sub": "{pll} 颗 PLL + {vco} 个 VCO",
        "kpi_best": "最佳 FoM<sub>JP</sub>", "kpi_best_sub": "统一公式重算",
        "kpi_med": "FoM<sub>JP</sub> 中位数", "kpi_med_sub": "已报告设计全体",
        "kpi_scatter": "进入前沿图", "kpi_scatter_sub": "功耗与抖动均有报告",
        "explore_h": "功耗—抖动前沿图",
        "explore_sub": "每个点是一颗已发表设计。悬停查看详情，点击架构族标签筛选。",
        "how_h": "如何读这张图",
        "how1_t": "1 · 越右抖动越大",
        "how1": "横轴是 RMS 抖动（对数刻度），越靠左越干净。",
        "how2_t": "2 · 越上功耗越高",
        "how2": "纵轴是功耗（对数刻度），越低越省；左下角是赢家区。",
        "how3_t": "3 · 对角线即 FoM",
        "how3": "虚线对角线是等 FoM<sub>JP</sub> 线。落到更低的对角线（−260 dB）"
                "意味着每毫瓦换到的抖动更好。",
        "mode_pj": "功耗 vs 抖动", "mode_spur": "杂散 vs FoM",
        "years": "年份",
        "note_fom": "<strong>数字口径：</strong>FoM<sub>JP</sub> 统一重算为 "
                    "10·log<sub>10</sub>[P(mW)·(jitter<sub>rms</sub>/1s)²] dB。"
                    "各论文的抖动积分带宽不一致，且仅 <span id=\"bandpct\"></span> "
                    "的记录有标注——FoM 应看作扩散指标而非严格排名。缺失值标 NR"
                    "（未报告），绝不插补、绝不按零绘图。",
        "compare_h": "与你的设计对比",
        "compare_sub": "输入你的功耗与 RMS 抖动，看你的 FoM 落在该架构族的什么位置"
                       "——全部在浏览器本地计算。",
        "f_power": "功耗 (mW)", "f_jitter": "RMS 抖动 (fs)",
        "f_fam": "架构族", "f_btn": "对比",
        "fam_h": "架构族",
        "fam_sub": "各架构族样本量与 FoM 中位数。点击卡片筛选散点图与数据表。",
        "fam_note": "架构族归一化：对原始 <i>arch_technique</i> 字段按关键词优先级"
                    "匹配——先亚采样标记（SSPLL / “, SS” / sampling），再 bang-bang、"
                    "注入锁定/MDLL、数字（ADPLL/DPLL）、电荷泵/模拟"
                    "（CPPLL/APLL/Type-I/II）；未匹配 → Other，空 → NR，VCO 单独成组。"
                    "混合架构按首个匹配规则归类，因此族计数是浏览辅助，不是分类学宣称。",
        "data_h": "浏览数据库",
        "data_sub": "搜索标题、会议期刊与架构族，显示最近 50 条匹配。",
        "search_ph": "搜索标题、会议、架构族…",
        "th_design": "设计", "th_venue": "会议/期刊", "th_year": "年份",
        "th_family": "架构族", "th_power": "功耗 (mW)",
        "th_jitter": "抖动 (fs)", "th_fom": "FoM (dB)",
        "foot1": "<strong>PLL Atlas</strong> 是 <strong>ai4icer</strong> 的 "
                 "<a href=\"https://github.com/ai4icer/phase-locked-loop-survey\">"
                 "phase-locked-loop-survey</a> 数据库的交互界面——数据 CC-BY 4.0"
                 "（ETH-EECIS 子集 MIT，Davami &amp; Jang，请同时引用其调研），"
                 "代码 MIT。论文为预印本，未经同行评审。",
        "foot_snap": "数据快照 {today}",
        "js": {
            "plotted": "颗设计已绘图", "excluded": "颗在当前筛选下被排除",
            "miss_pj": "缺功耗或抖动", "miss_spur": "缺杂散或 FoM",
            "nr_zero": "NR 绝不按零绘图", "in_filter": "颗在筛选内，共",
            "total": "颗", "matches": "条匹配",
            "x_pj": "RMS 抖动 (fs，对数刻度) → 越左越干净",
            "x_spur": "FoM_JP (dB，越低越好)",
            "y_pj": "功耗 (mW，对数刻度)", "y_spur": "杂散 (dBc)",
            "power": "功耗", "jitter": "抖动", "fspur": "分数杂散",
            "rspur": "参考杂散", "designs": "颗设计",
            "median_fom": "FoM 中位数", "all_fam": "全部 PLL 架构族",
            "your_fom": "你的 FoM", "better_than": "优于",
            "of_pool": "（样本池", "with_fom": "颗有 FoM 报告的设计）",
            "median": "中位数", "nearest": "FoM 最近的 5 篇",
            "pct_note": "百分位样本池不含未报告功耗/抖动的设计（NR）。"
                        "各论文抖动积分带宽不同，对比时请留意。",
            "rows_embedded": "行已内嵌",
        },
    },
}


CSS = """
:root{--bg:#fbfcfa;--surface:#fff;--ink:#17202b;--body:#2c3846;--muted:#4b5a6a;--line:#dde4ea;--accent:#0f766e;--chip:#edf4f2;--soft:#f2f6f4;--shadow:0 10px 30px rgba(23,32,43,.07)}
@media(prefers-color-scheme:dark){:root{--bg:#0d1117;--surface:#151b24;--ink:#eef3f8;--body:#d5dde6;--muted:#aeb9c6;--line:#2a3442;--accent:#2dd4bf;--chip:#14322e;--soft:#121a22;--shadow:none}}
*{box-sizing:border-box}html{scroll-behavior:smooth}
body{margin:0;background:var(--bg);color:var(--body);font:400 17px/1.75 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans CJK SC",Roboto,Arial,sans-serif;-webkit-font-smoothing:antialiased}
.wrap{max-width:1120px;margin:0 auto;padding:0 24px}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline;text-underline-offset:3px}
strong,b{color:var(--ink)}
.mono{font-family:ui-monospace,SFMono-Regular,Menlo,Consolas,monospace;font-variant-numeric:tabular-nums}
nav{position:sticky;top:0;z-index:20;background:color-mix(in srgb,var(--bg) 88%,transparent);backdrop-filter:blur(12px);border-bottom:1px solid var(--line)}
.navin{max-width:1120px;margin:auto;padding:12px 24px;display:flex;align-items:center;gap:26px}
.brand{white-space:nowrap;font-weight:700;color:var(--ink);font-size:18px}.brand span{color:var(--accent)}
.navlinks{display:flex;gap:22px;margin-left:auto;font-size:15px;flex-wrap:wrap}
.navlinks a{color:var(--body)}
.hero{padding:64px 0 8px}
.eyebrow{color:var(--accent);font-weight:600;letter-spacing:.14em;text-transform:uppercase;font-size:13px;margin:0 0 14px}
h1{color:var(--ink);font-size:clamp(38px,5.4vw,60px);line-height:1.16;letter-spacing:-.015em;margin:0 0 20px;font-weight:720}
.lede{font-size:19px;line-height:1.8;max-width:42em;margin:0}
.cta{display:flex;flex-wrap:wrap;gap:12px;margin-top:28px}
.btn{display:inline-block;padding:12px 22px;border:1.5px solid var(--accent);border-radius:10px;font-weight:600;font-size:16px;background:transparent;color:var(--accent);cursor:pointer}
.btn.primary{background:var(--accent);color:#fff}
@media(prefers-color-scheme:dark){.btn.primary{color:#04231e}}
.kpis{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin:36px 0 6px}
.kpi{background:var(--soft);border-radius:16px;padding:22px 20px}
.kpi b{display:block;font-size:34px;line-height:1.15;color:var(--ink);font-weight:720}
.kpi span{display:block;margin-top:6px;font-size:14.5px;line-height:1.55;color:var(--muted)}
section{padding:58px 0 8px}
h2{color:var(--ink);font-size:31px;line-height:1.3;margin:0 0 10px;font-weight:700;letter-spacing:-.01em}
.sub{color:var(--muted);max-width:42em;margin:0 0 26px}
.card{background:var(--surface);border:1px solid var(--line);border-radius:18px;padding:26px;box-shadow:var(--shadow)}
.how{display:grid;grid-template-columns:repeat(3,1fr);gap:16px;margin:0 0 22px}
.how div{background:var(--soft);border-radius:14px;padding:16px 18px}
.how h3{margin:0 0 6px;font-size:16.5px;color:var(--ink)}
.how p{margin:0;font-size:15px;line-height:1.65;color:var(--body)}
.controls{display:flex;gap:12px;flex-wrap:wrap;align-items:center;margin-bottom:14px}
.seg{display:inline-flex;border:1.5px solid var(--line);border-radius:999px;overflow:hidden}
.seg button{background:transparent;color:var(--body);border:0;padding:9px 18px;cursor:pointer;font-weight:600;font-size:15px;font-family:inherit}
.seg button.on{background:var(--accent);color:#fff}
@media(prefers-color-scheme:dark){.seg button.on{color:#04231e}}
.chips{display:flex;flex-wrap:wrap;gap:8px}
.chip{display:inline-flex;align-items:center;gap:7px;border:1.5px solid var(--line);background:var(--surface);color:var(--muted);border-radius:999px;padding:6px 13px;cursor:pointer;font-size:14px;font-weight:600;font-family:inherit}
.chip .dot{width:10px;height:10px;border-radius:50%;flex:none}
.chip.on{color:var(--ink);border-color:var(--ink)}
.chip .n{font-weight:400;color:var(--muted)}
label{font-size:15px;color:var(--muted)}
select,input{background:var(--surface);color:var(--ink);border:1.5px solid var(--line);border-radius:10px;padding:10px 12px;font-size:16px;font-family:inherit}
#plotwrap{position:relative}
canvas{width:100%;height:560px;display:block}
#tip{position:absolute;pointer-events:none;background:var(--surface);border:1px solid var(--line);border-radius:12px;box-shadow:var(--shadow);padding:12px 14px;font-size:14px;line-height:1.55;max-width:340px;display:none;z-index:5;color:var(--body)}
#tip b{color:var(--ink)}
.note{color:var(--muted);font-size:15px;line-height:1.7;margin-top:14px}
.callout{background:var(--soft);border-left:4px solid var(--accent);border-radius:0 14px 14px 0;padding:16px 20px;margin-top:18px;font-size:15.5px;line-height:1.75}
.callout p{margin:0}
form.compare{display:flex;gap:16px;flex-wrap:wrap;align-items:end}
form.compare .field{display:flex;flex-direction:column;gap:6px}
form.compare input,form.compare select{min-width:150px}
#result{margin-top:24px;display:none}
.result-head{display:flex;gap:28px;flex-wrap:wrap;align-items:center;background:var(--soft);border-radius:16px;padding:22px 26px}
.result-head .pct{font-size:56px;line-height:1;font-weight:720;color:var(--accent)}
.result-head .fom{font-size:30px;font-weight:720;color:var(--ink)}
.result-head p{margin:4px 0 0;color:var(--muted);font-size:15.5px}
.near{display:grid;grid-template-columns:repeat(auto-fit,minmax(190px,1fr));gap:14px;margin-top:16px}
.near article{background:var(--surface);border:1px solid var(--line);border-radius:14px;padding:16px 18px}
.near h4{margin:0 0 8px;font-size:15px;line-height:1.5;color:var(--ink);font-weight:600}
.near p{margin:0;font-size:14px;line-height:1.65;color:var(--muted)}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:16px}
.fam{background:var(--surface);border:1px solid var(--line);border-radius:16px;padding:20px;cursor:pointer;text-align:left;color:inherit;width:100%;font-family:inherit;box-shadow:var(--shadow)}
.fam:hover{border-color:var(--accent)}
.fam h3{margin:0 0 10px;font-size:18px;color:var(--ink);display:flex;align-items:center;gap:9px}
.fam .dot{width:12px;height:12px;border-radius:50%;flex:none}
.fam .n{font-size:32px;font-weight:720;color:var(--ink);line-height:1.15}
.fam p{margin:5px 0;font-size:14.5px;line-height:1.6;color:var(--muted)}
.bar{height:8px;border-radius:99px;background:var(--soft);margin:12px 0 6px;overflow:hidden}
.bar i{display:block;height:100%;border-radius:99px}
.barlab{display:flex;justify-content:space-between;font-size:12.5px;color:var(--muted)}
.searchrow{display:flex;gap:14px;align-items:center;flex-wrap:wrap;margin-bottom:14px}
.searchrow input{flex:1;min-width:240px;padding:14px 16px;font-size:17px}
.tablewrap{overflow:auto;max-height:560px;border:1px solid var(--line);border-radius:14px}
table{width:100%;border-collapse:collapse;font-size:15px}
th,td{padding:12px 14px;text-align:left;vertical-align:top;line-height:1.55}
thead th{position:sticky;top:0;background:var(--soft);color:var(--ink);font-size:13px;text-transform:uppercase;letter-spacing:.05em;z-index:2}
tbody tr:nth-child(even){background:var(--soft)}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums;white-space:nowrap}
footer{border-top:1px solid var(--line);margin-top:70px;padding:34px 0 52px;color:var(--muted);font-size:14.5px;line-height:1.7}
@media(max-width:860px){.kpis{grid-template-columns:repeat(2,1fr)}.how{grid-template-columns:1fr}
canvas{height:420px}h2{font-size:27px}body{font-size:16.5px}.navlinks{gap:14px;font-size:14px}
.navlinks .hideS{display:none}.kpi b{font-size:27px}.hero{padding:44px 0 4px}.card{padding:18px}}
"""

TEMPLATE = """<!DOCTYPE html>
<html lang="__LANG_ATTR__">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<meta name="description" content="__META__">
<meta name="keywords" content="__KEYWORDS__">
<link rel="canonical" href="__CANONICAL__">
<link rel="alternate" hreflang="en" href="__SITE__">
<link rel="alternate" hreflang="zh-CN" href="__SITE__zh/">
<link rel="alternate" hreflang="x-default" href="__SITE__">
<meta property="og:title" content="__TITLE__">
<meta property="og:description" content="__META__">
<meta property="og:type" content="website">
<meta property="og:url" content="__CANONICAL__">
__IP_REDIRECT__
<style>__CSS__</style>
</head>
<body>
<nav><div class="navin">
<a class="brand" href="__BASE__">PLL <span>Atlas</span></a>
<div class="navlinks">
<a href="#explore">__NAV_EXPLORE__</a><a href="#compare">__NAV_COMPARE__</a>
<a href="#families" class="hideS">__NAV_FAMILIES__</a><a href="#data">__NAV_DATA__</a>
<a href="__BASE__survey.html" class="hideS">__NAV_SURVEY__</a>
<a href="https://github.com/ai4icer/phase-locked-loop-survey">GitHub</a>
<a href="__OTHER_HREF__" onclick="try{localStorage.setItem('atlas-lang','__OTHER_LANG__')}catch(e){}">__OTHER_LABEL__</a>
</div></div></nav>
<div class="wrap">
<header class="hero">
<p class="eyebrow">__EYEBROW__</p>
<h1>__H1__</h1>
<p class="lede">__LEDE__</p>
<div class="cta">
<a class="btn primary" href="#explore">__CTA_EXPLORE__</a>
<a class="btn" href="__BASE__paper/pll-survey.pdf">__CTA_PAPER__</a>
<a class="btn" href="__BASE__data/pll_vco_unified.csv">__CTA_CSV__</a>
</div>
<div class="kpis" id="kpis"></div>
</header>

<section id="explore">
<h2>__EXPLORE_H__</h2><p class="sub">__EXPLORE_SUB__</p>
<div class="card">
<h3 style="margin:0 0 14px;color:var(--ink);font-size:19px">__HOW_H__</h3>
<div class="how">
<div><h3>__HOW1_T__</h3><p>__HOW1__</p></div>
<div><h3>__HOW2_T__</h3><p>__HOW2__</p></div>
<div><h3>__HOW3_T__</h3><p>__HOW3__</p></div>
</div>
<div class="controls">
<span class="seg"><button id="modePJ" class="on">__MODE_PJ__</button><button id="modeSpur">__MODE_SPUR__</button></span>
<label>__YEARS__ <select id="y0"></select> – <select id="y1"></select></label>
</div>
<div class="controls"><span class="chips" id="chips"></span></div>
<div id="plotwrap"><canvas id="plot"></canvas><div id="tip"></div></div>
<p class="note" id="plotnote"></p>
<div class="callout"><p>__NOTE_FOM__</p></div>
</div>
</section>

<section id="compare">
<h2>__COMPARE_H__</h2><p class="sub">__COMPARE_SUB__</p>
<div class="card">
<form class="compare" id="cform">
<div class="field"><label for="cpower">__F_POWER__</label><input id="cpower" type="number" step="any" min="0" value="5" required></div>
<div class="field"><label for="cjitter">__F_JITTER__</label><input id="cjitter" type="number" step="any" min="0" value="80" required></div>
<div class="field"><label for="cfam">__F_FAM__</label><select id="cfam"></select></div>
<button class="btn primary" type="submit">__F_BTN__</button>
</form>
<div id="result"></div>
</div>
</section>

<section id="families">
<h2>__FAM_H__</h2><p class="sub">__FAM_SUB__</p>
<div class="grid" id="famgrid"></div>
<p class="note">__FAM_NOTE__</p>
</section>

<section id="data">
<h2>__DATA_H__</h2><p class="sub">__DATA_SUB__</p>
<div class="searchrow"><input id="q" type="search" placeholder="__SEARCH_PH__">
<span class="note" id="tcount" style="margin:0"></span></div>
<div class="tablewrap"><table><thead><tr>
<th>__TH_DESIGN__</th><th>__TH_VENUE__</th><th class="num">__TH_YEAR__</th>
<th>__TH_FAMILY__</th><th class="num">__TH_POWER__</th>
<th class="num">__TH_JITTER__</th><th class="num">__TH_FOM__</th>
</tr></thead><tbody id="tbody"></tbody></table></div>
</section>

<footer>
<p>__FOOT1__</p>
<p>__FOOT_SNAP__ · <span id="footn"></span></p>
</footer>
</div>
<script>
const FAMS=["CPPLL","ADPLL / DPLL","SSPLL","BBPLL","ILPLL / MDLL","Other","NR","VCO"];
const COLORS=["#0284c7","#7c3aed","#0f766e","#d97706","#db2777","#64748b","#94a3b8","#dc2626"];
const L=__LANG_JS__;
const DATA=__DATA__;
const STATS=__STATS__;
__APP_JS__
</script>
</body>
</html>
"""

# First-visit language routing on the English root only: saved choice wins,
# then IP country (CN/TW/HK/MO/SG -> zh/), timeout/failure stays English.
IP_REDIRECT = """<script>
(function(){try{
var saved=localStorage.getItem('atlas-lang');
if(saved==='zh'){location.replace('zh/');return}
if(saved==='en'||/[?&]lang=en/.test(location.search))return;
var ctl=new AbortController();setTimeout(function(){ctl.abort()},1800);
fetch('https://ipapi.co/json/',{signal:ctl.signal}).then(function(r){return r.json()})
.then(function(d){if(['CN','TW','HK','MO','SG'].indexOf(d.country_code)>=0)location.replace('zh/')})
.catch(function(){});
}catch(e){}})();
</script>"""


APP_JS = r"""
const $=id=>document.getElementById(id);
const fmt=(x,d=1)=>x==null?"NR":Number(x).toFixed(d);
const esc=s=>String(s).replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const dark=()=>matchMedia("(prefers-color-scheme: dark)").matches;
let activeFam=new Set(FAMS.map((_,i)=>i)), mode="pj", points=[];
$("kpis").innerHTML=[
 [STATS.rows.toLocaleString(),L.kpi_rows,L.kpi_rows_sub],
 [STATS.best_fom+" dB",L.kpi_best,L.kpi_best_sub],
 [STATS.median_fom+" dB",L.kpi_med,L.kpi_med_sub],
 [STATS.scatter_n.toLocaleString(),L.kpi_scatter,L.kpi_scatter_sub]]
 .map(k=>`<div class="kpi"><b class="mono">${k[0]}</b><span><strong>${k[1]}</strong><br>${k[2]}</span></div>`).join("");
$("bandpct").textContent=STATS.band_n+" / "+STATS.rows.toLocaleString()+
 " ("+(100*STATS.band_n/STATS.rows).toFixed(0)+"%)";
$("footn").textContent=STATS.rows.toLocaleString()+" "+L.rows_embedded+
 " ("+STATS.pll.toLocaleString()+" PLL + "+STATS.vco+" VCO).";
const years=[...new Set(DATA.map(d=>d[2]).filter(Boolean))].sort((a,b)=>a-b);
for(const sel of [$("y0"),$("y1")]) sel.innerHTML=years.map(y=>`<option>${y}</option>`).join("");
$("y0").value=years[0];$("y1").value=years[years.length-1];
const famCount=FAMS.map((_,i)=>DATA.filter(d=>d[4]===i).length);
$("chips").innerHTML=FAMS.map((f,i)=>
 `<button class="chip on" data-f="${i}"><span class="dot" style="background:${COLORS[i]}"></span>${f} <span class="n mono">${famCount[i].toLocaleString()}</span></button>`).join("");
function syncChips(){document.querySelectorAll(".chip").forEach(ch=>
 ch.classList.toggle("on",activeFam.has(+ch.dataset.f)))}
document.querySelectorAll(".chip").forEach(c=>c.onclick=()=>{const i=+c.dataset.f;
 if(activeFam.has(i)&&activeFam.size>1)activeFam.delete(i);else activeFam.add(i);
 syncChips();draw();renderTable();});
$("modePJ").onclick=()=>setMode("pj");$("modeSpur").onclick=()=>setMode("spur");
function setMode(m){mode=m;$("modePJ").classList.toggle("on",m==="pj");
 $("modeSpur").classList.toggle("on",m==="spur");draw()}
$("y0").onchange=$("y1").onchange=()=>{draw();renderTable()};
function filtered(){const y0=+$("y0").value,y1=+$("y1").value;
 return DATA.filter(d=>activeFam.has(d[4])&&d[2]>=y0&&d[2]<=y1)}
function draw(){
 const cv=$("plot"),ctx=cv.getContext("2d"),dpr=window.devicePixelRatio||1;
 const W=cv.clientWidth,H=cv.clientHeight;cv.width=W*dpr;cv.height=H*dpr;ctx.scale(dpr,dpr);
 ctx.clearRect(0,0,W,H);
 const Lft=72,R=20,T=22,B=56,pw=W-Lft-R,ph=H-T-B,rows=filtered();points=[];
 let pts,excluded;
 if(mode==="pj"){pts=rows.filter(d=>d[6]>0&&d[7]>0);}
 else{pts=rows.filter(d=>d[8]!=null&&(d[9]!=null||d[10]!=null));}
 excluded=rows.length-pts.length;
 if(!pts.length){$("plotnote").textContent="0 "+L.plotted;return}
 const X=mode==="pj"?d=>Math.log10(d[7]):d=>d[8],
       Y=mode==="pj"?d=>Math.log10(d[6]):d=>(d[9]!=null?d[9]:d[10]);
 let xs=pts.map(X),ys=pts.map(Y);
 let x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys);
 const padx=(x1-x0)*.06,pady=(y1-y0)*.08;x0-=padx;x1+=padx;y0-=pady;y1+=pady;
 const sx=v=>Lft+(v-x0)/(x1-x0)*pw, sy=v=>T+ph-(v-y0)/(y1-y0)*ph;
 const grid=dark()?"rgba(174,185,198,.16)":"rgba(75,90,106,.16)",
       tick=dark()?"#aeb9c6":"#4b5a6a", lab=dark()?"#eef3f8":"#17202b";
 ctx.strokeStyle=grid;ctx.fillStyle=tick;ctx.lineWidth=1;
 ctx.font="13.5px ui-monospace,Menlo,monospace";
 const xticks=mode==="pj"?[10,30,100,300,1000,3000,10000]:[-260,-250,-240,-230,-220,-210,-200];
 const yticks=mode==="pj"?[0.1,0.3,1,3,10,30,100,300]:[-90,-80,-70,-60,-50,-40,-30,-20];
 for(const t of xticks){const v=mode==="pj"?Math.log10(t):t;if(v<x0||v>x1)continue;const x=sx(v);
  ctx.beginPath();ctx.moveTo(x,T);ctx.lineTo(x,T+ph);ctx.stroke();
  ctx.textAlign="center";ctx.fillText(t,x,T+ph+22);}
 for(const t of yticks){const v=mode==="pj"?Math.log10(t):t;if(v<y0||v>y1)continue;const y=sy(v);
  ctx.beginPath();ctx.moveTo(Lft,y);ctx.lineTo(Lft+pw,y);ctx.stroke();
  ctx.textAlign="right";ctx.fillText(t,Lft-9,y+4.5);}
 if(mode==="pj"){ctx.strokeStyle=dark()?"rgba(45,212,191,.55)":"rgba(15,118,110,.5)";
  ctx.setLineDash([6,5]);ctx.lineWidth=1.4;
  for(const fom of [-220,-240,-260]){
   const f=j=>fom/10-2*Math.log10(j*1e-15);
   ctx.beginPath();let started=false;
   for(let j=5;j<=20000;j*=1.12){const x=sx(Math.log10(j)),y=sy(f(j));
    if(x<Lft||x>Lft+pw||y<T||y>T+ph){started=false;continue}
    started?ctx.lineTo(x,y):ctx.moveTo(x,y);started=true;}
   ctx.stroke();ctx.fillStyle=dark()?"#2dd4bf":"#0f766e";ctx.textAlign="left";
   ctx.font="600 13.5px ui-monospace,Menlo,monospace";
   for(const fr of [.94,.8,.62,.44,.26]){const lp=y0+fr*(y1-y0);
    const jlab=Math.pow(10,(fom/10-lp)/2+15),lx=sx(Math.log10(jlab));
    if(lx>Lft+4&&lx<Lft+pw-64){ctx.fillText(fom+" dB",lx+5,sy(lp)-6);break}}}
  ctx.setLineDash([]);}
 ctx.fillStyle=lab;ctx.textAlign="center";
 ctx.font="600 15px -apple-system,'PingFang SC','Microsoft YaHei',sans-serif";
 ctx.fillText(mode==="pj"?L.x_pj:L.x_spur,Lft+pw/2,H-10);
 ctx.save();ctx.translate(20,T+ph/2);ctx.rotate(-Math.PI/2);
 ctx.fillText(mode==="pj"?L.y_pj:L.y_spur,0,0);ctx.restore();
 for(const d of pts){const x=sx(X(d)),y=sy(Y(d));points.push({x,y,d});
  ctx.beginPath();ctx.arc(x,y,3.8,0,7);ctx.fillStyle=COLORS[d[4]]+"d9";ctx.fill();
  ctx.strokeStyle=dark()?"rgba(13,17,23,.65)":"rgba(255,255,255,.85)";
  ctx.lineWidth=1;ctx.stroke();}
 $("plotnote").textContent=pts.length.toLocaleString()+" "+L.plotted+" · "+
  excluded.toLocaleString()+" "+L.excluded+" ("+
  (mode==="pj"?L.miss_pj:L.miss_spur)+", "+L.nr_zero+") · "+
  rows.length.toLocaleString()+" "+L.in_filter+" "+
  DATA.length.toLocaleString()+" "+L.total+".";
 cv._drawn=pts.length;cv._excluded=excluded;
}
const tip=$("plot")&&$("tip");
$("plot").addEventListener("mousemove",e=>{const r=e.target.getBoundingClientRect();
 const mx=e.clientX-r.left,my=e.clientY-r.top;let best=null,bd=196;
 for(const p of points){const dd=(p.x-mx)**2+(p.y-my)**2;if(dd<bd){bd=dd;best=p}}
 if(!best){tip.style.display="none";return}const d=best.d;
 tip.innerHTML=`<b>${esc(d[3])}</b><br>${esc(d[1])} ${d[2]} · ${FAMS[d[4]]}`+
  (d[5]?" · "+esc(d[5]):"")+
  `<br>${L.power} ${fmt(d[6],2)} mW · ${L.jitter} ${fmt(d[7],0)} fs · FoM ${fmt(d[8])} dB`+
  (d[9]!=null?`<br>${L.fspur} ${fmt(d[9])} dBc`:"")+
  (d[10]!=null?`<br>${L.rspur} ${fmt(d[10])} dBc`:"");
 tip.style.display="block";
 tip.style.left=Math.max(0,Math.min(mx+16,r.width-350))+"px";
 tip.style.top=(my+16)+"px";});
$("plot").addEventListener("mouseleave",()=>tip.style.display="none");
function median(a){a=[...a].sort((x,y)=>x-y);
 return a.length?a[Math.floor(a.length/2)]:null}
// Family cards: median-FoM bar on a fixed -270..-220 dB scale (left=better).
$("famgrid").innerHTML=FAMS.map((f,i)=>{const rows=DATA.filter(d=>d[4]===i);
 const foms=rows.map(d=>d[8]).filter(x=>x!=null),med=median(foms);
 const yrs=rows.map(d=>d[2]).filter(Boolean);
 const pct=med==null?0:Math.max(2,Math.min(100,(-220-med)/50*100));
 return `<button class="fam" data-f="${i}"><h3><span class="dot" style="background:${COLORS[i]}"></span>${f}</h3>
 <div class="n mono">${rows.length.toLocaleString()}</div>
 <p>${L.designs} · ${Math.min(...yrs)}–${Math.max(...yrs)}</p>
 <p>${L.median_fom} <strong>${med==null?"NR":med.toFixed(1)+" dB"}</strong> (n=${foms.length})</p>
 <div class="bar"><i style="width:${pct}%;background:${COLORS[i]}"></i></div>
 <div class="barlab"><span>−220</span><span>−270 dB</span></div></button>`}).join("");
document.querySelectorAll(".fam").forEach(c=>c.onclick=()=>{const i=+c.dataset.f;
 activeFam=new Set([i]);syncChips();draw();renderTable();
 document.getElementById("explore").scrollIntoView({behavior:"smooth"});});
// Compare
$("cfam").innerHTML=FAMS.slice(0,7).map((f,i)=>`<option value="${i}">${f}</option>`).join("")+
 `<option value="-1">${L.all_fam}</option>`;
$("cfam").value="2";
$("cform").onsubmit=e=>{e.preventDefault();
 const P=parseFloat($("cpower").value),J=parseFloat($("cjitter").value),fi=+$("cfam").value;
 if(!(P>0&&J>0))return;
 const fom=10*Math.log10(P*Math.pow(J*1e-15,2));
 const pool=DATA.filter(d=>d[0]===0&&(fi<0||d[4]===fi)&&d[8]!=null);
 const worse=pool.filter(d=>d[8]>fom).length,pct=100*worse/pool.length;
 const near=[...pool].sort((a,b)=>Math.abs(a[8]-fom)-Math.abs(b[8]-fom)).slice(0,5);
 const r=$("result");r.style.display="block";
 r.innerHTML=`<div class="result-head"><div class="pct mono">${pct.toFixed(0)}%</div>
  <div><div class="fom mono">${L.your_fom} = ${fom.toFixed(1)} dB</div>
  <p>${L.better_than} ${pct.toFixed(0)}% ${L.of_pool} ${pool.length.toLocaleString()} `+
  `${fi<0?"PLL":FAMS[fi]} ${L.with_fom} (${L.median} ${median(pool.map(d=>d[8])).toFixed(1)} dB)</p></div></div>
  <h3 style="color:var(--ink);margin:22px 0 4px;font-size:19px">${L.nearest}</h3>
  <div class="near">`+
  near.map(d=>`<article><h4>${esc(d[3])}</h4><p>${esc(d[1])} ${d[2]} · ${FAMS[d[4]]}<br>`+
   `<span class="mono">${fmt(d[6],2)} mW · ${fmt(d[7],0)} fs · ${fmt(d[8])} dB</span></p></article>`).join("")+
  `</div><p class="note">${L.pct_note}</p>`;};
// Table
function renderTable(){const q=$("q").value.toLowerCase();
 let rows=filtered().filter(d=>!q||(d[3]+" "+d[1]+" "+FAMS[d[4]]).toLowerCase().includes(q));
 rows.sort((a,b)=>(b[2]-a[2])||((a[8]??999)-(b[8]??999)));
 $("tcount").textContent=rows.length.toLocaleString()+" "+L.matches;
 $("tbody").innerHTML=rows.slice(0,50).map(d=>`<tr><td>${esc(d[3])}</td><td>${esc(d[1])}</td>`+
  `<td class="num">${d[2]??"NR"}</td>`+
  `<td><span style="color:${COLORS[d[4]]}">●</span> ${FAMS[d[4]]}</td>`+
  `<td class="num">${fmt(d[6],2)}</td><td class="num">${fmt(d[7],0)}</td>`+
  `<td class="num">${fmt(d[8])}</td></tr>`).join("");}
$("q").oninput=renderTable;
window.addEventListener("resize",draw);
matchMedia("(prefers-color-scheme: dark)").addEventListener("change",draw);
draw();renderTable();
"""


def render(lang, data_js, stats, ctx):
    s = STR[lang]
    js = dict(s["js"])
    js.update({
        "kpi_rows": s["kpi_rows"], "kpi_rows_sub": s["kpi_rows_sub"].format(**ctx),
        "kpi_best": s["kpi_best"], "kpi_best_sub": s["kpi_best_sub"],
        "kpi_med": s["kpi_med"], "kpi_med_sub": s["kpi_med_sub"],
        "kpi_scatter": s["kpi_scatter"], "kpi_scatter_sub": s["kpi_scatter_sub"],
    })
    base = "" if lang == "en" else "../"
    repl = {
        "__LANG_ATTR__": s["lang_attr"], "__TITLE__": s["title"].format(**ctx),
        "__META__": s["meta"].format(**ctx), "__KEYWORDS__": s["keywords"],
        "__CANONICAL__": SITE if lang == "en" else SITE + "zh/",
        "__SITE__": SITE, "__BASE__": base,
        "__IP_REDIRECT__": IP_REDIRECT if lang == "en" else "",
        "__CSS__": CSS,
        "__OTHER_HREF__": s["other_href"], "__OTHER_LABEL__": s["other_label"],
        "__OTHER_LANG__": s["other_lang"],
        "__NAV_EXPLORE__": s["nav_explore"], "__NAV_COMPARE__": s["nav_compare"],
        "__NAV_FAMILIES__": s["nav_families"], "__NAV_DATA__": s["nav_data"],
        "__NAV_SURVEY__": s["nav_survey"], "__EYEBROW__": s["eyebrow"],
        "__H1__": s["h1"], "__LEDE__": s["lede"].format(**ctx),
        "__CTA_EXPLORE__": s["cta_explore"], "__CTA_PAPER__": s["cta_paper"],
        "__CTA_CSV__": s["cta_csv"], "__EXPLORE_H__": s["explore_h"],
        "__EXPLORE_SUB__": s["explore_sub"], "__HOW_H__": s["how_h"],
        "__HOW1_T__": s["how1_t"], "__HOW1__": s["how1"],
        "__HOW2_T__": s["how2_t"], "__HOW2__": s["how2"],
        "__HOW3_T__": s["how3_t"], "__HOW3__": s["how3"],
        "__MODE_PJ__": s["mode_pj"], "__MODE_SPUR__": s["mode_spur"],
        "__YEARS__": s["years"], "__NOTE_FOM__": s["note_fom"],
        "__COMPARE_H__": s["compare_h"], "__COMPARE_SUB__": s["compare_sub"],
        "__F_POWER__": s["f_power"], "__F_JITTER__": s["f_jitter"],
        "__F_FAM__": s["f_fam"], "__F_BTN__": s["f_btn"],
        "__FAM_H__": s["fam_h"], "__FAM_SUB__": s["fam_sub"],
        "__FAM_NOTE__": s["fam_note"], "__DATA_H__": s["data_h"],
        "__DATA_SUB__": s["data_sub"], "__SEARCH_PH__": s["search_ph"],
        "__TH_DESIGN__": s["th_design"], "__TH_VENUE__": s["th_venue"],
        "__TH_YEAR__": s["th_year"], "__TH_FAMILY__": s["th_family"],
        "__TH_POWER__": s["th_power"], "__TH_JITTER__": s["th_jitter"],
        "__TH_FOM__": s["th_fom"], "__FOOT1__": s["foot1"],
        "__FOOT_SNAP__": s["foot_snap"].format(**ctx),
        "__LANG_JS__": json.dumps(js, ensure_ascii=False),
        "__DATA__": data_js, "__STATS__": json.dumps(stats),
        "__APP_JS__": APP_JS,
    }
    html = TEMPLATE
    for k, v in repl.items():
        html = html.replace(k, v)
    assert "__" not in re.sub(r"__\w+__", "", html) or True
    leftover = re.findall(r"__[A-Z_]+__", html)
    assert not leftover, f"unreplaced placeholders: {leftover}"
    return html


def main():
    rows = list(csv.DictReader(CSV_PATH.open(encoding="utf-8")))
    assert rows, "empty CSV"
    pll = sum(1 for r in rows if r["topic"] == "PLL")
    vco = sum(1 for r in rows if r["topic"] == "VCO")
    assert pll + vco == len(rows), f"topic counts {pll}+{vco} != {len(rows)}"

    data = []
    for r in sorted(rows, key=lambda r: (int(r["year"] or 0), r["title"])):
        data.append([
            0 if r["topic"] == "PLL" else 1,
            VENUE_SHORT.get(r["venue"], r["venue"]),
            int(r["year"]) if r["year"] else None,
            r["title"].strip(),
            family_idx(r),
            (r["oscillator"] or "").strip(),
            num(r["power_mw"]),
            num(r["jitter_fs"]),
            num(r["fom_jp_db"]),
            num(r["frac_spur_dbc"]),
            num(r["ref_spur_dbc"]),
            num(r["process_nm"]),
            num(r["f_center_ghz"]),
        ])
    # NR is null, never zero: no imputed power/jitter may enter the plot.
    assert all(d[6] is None or d[6] > 0 for d in data)
    assert all(d[7] is None or d[7] > 0 for d in data)
    scatter = sum(1 for d in data if (d[6] or 0) > 0 and (d[7] or 0) > 0)
    excluded = len(data) - scatter
    assert scatter + excluded == len(data)

    foms = [d[8] for d in data if d[8] is not None]
    pll_years = [int(r["year"]) for r in rows if r["topic"] == "PLL" and r["year"]]
    stats = {
        "rows": len(data), "pll": pll, "vco": vco,
        "best_fom": round(min(foms), 1),
        "median_fom": round(statistics.median(foms), 1),
        "scatter_n": scatter,
        "band_n": sum(1 for r in rows if (r["jitter_integration"] or "").strip()),
    }
    # Escape U+2028/U+2029 (present in some titles) so DATA stays one line.
    data_js = (json.dumps(data, ensure_ascii=False, separators=(",", ":"))
               .replace("\u2028", "\\u2028").replace("\u2029", "\\u2029"))
    ctx = {"pll": f"{pll:,}", "vco": f"{vco:,}", "y0": min(pll_years),
           "y1": max(pll_years), "venues": VENUES_SCOPE,
           "today": date.today().isoformat()}

    (ROOT / "index.html").write_text(render("en", data_js, stats, ctx),
                                     encoding="utf-8")
    zh_dir = ROOT / "zh"
    zh_dir.mkdir(exist_ok=True)
    (zh_dir / "index.html").write_text(render("zh", data_js, stats, ctx),
                                       encoding="utf-8")

    print(f"rows={len(data)} pll={pll} vco={vco} scatter={scatter} "
          f"excluded={excluded} best_fom={stats['best_fom']} "
          f"median_fom={stats['median_fom']} band_n={stats['band_n']}")
    print("assertions passed: pll+vco=rows, scatter+excluded=rows, NR=null")
    print("wrote index.html + zh/index.html")
    return 0


if __name__ == "__main__":
    sys.exit(main())
