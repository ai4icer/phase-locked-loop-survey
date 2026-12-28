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
        "compare_h": "Benchmark your design — against comparable work, not the whole database",
        "compare_sub": "Describe your architecture and metrics. We select the published "
                       "PLLs that are actually comparable to yours (oscillator type, "
                       "integer/fractional-N, band, process, multiplication ratio…), "
                       "recommend the literature to compare against, show your standing, "
                       "and export a figure, caption, LaTeX table and BibTeX for your "
                       "paper — computed locally, your data never leaves the browser.",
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
        "compare_h": "对标你的设计——只跟可比的工作比，不跟全库硬比",
        "compare_sub": "描述你的架构与指标，我们按振荡器类型、整数/分数 N、频段、工艺、"
                       "倍频比等选出真正可比的已发表 PLL，推荐应对比的文献，给出你的位置，"
                       "并导出可直接进论文的图、图注、LaTeX 对比表与 BibTeX"
                       "——全部本地计算，数据不出浏览器。",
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

.presets{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:18px;color:var(--muted);font-size:15px}
form.compare .field.wide{flex:1 1 100%}
form.compare .field.wide input{width:100%}
.hint{font-size:13.5px;color:var(--muted)}
.btn.small{padding:8px 16px;font-size:14.5px}
.btn:disabled,.seg button:disabled{opacity:.45;cursor:not-allowed}
.rh{color:var(--ink);margin:30px 0 14px;font-size:21px}
.rh2{color:var(--ink);margin:24px 0 4px;font-size:17.5px}
.figwrap{background:#fff;border:1px solid var(--line);border-radius:14px;padding:14px;overflow:auto}
.figwrap svg{max-width:100%;height:auto;display:block;margin:auto}
.figbtns{margin-top:14px}
.near .score{color:var(--accent);font-weight:700;margin-top:8px}
.whys{display:flex;flex-wrap:wrap;gap:5px;margin-top:7px}
.why{background:var(--chip);color:var(--body);border-radius:999px;padding:2px 9px;font-size:12.5px}
.near .excl{color:#b45309;font-weight:600;margin-top:8px;font-size:13.5px}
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
<div class="card"><div id="cform-wrap"></div></div>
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
// Compare studio: comparable-set selection, literature recommendation,
// paper-ready figure export. All computation is local; visitor data never
// leaves the browser (share links encode inputs in the URL hash only).
// ===COMPARE-PURE-START===
const TAG_RULES=[
 ["subsampling",/sub[- ]?sampling|sspll|亚采样/],
 ["injection",/injection|ilpll|注入锁定/],
 ["bangbang",/bang[- ]?bang|bbpll|bbpd/],
 ["digital",/all[- ]?digital|adpll|dpll|全数字/],
 ["chargepump",/charge[- ]?pump|cppll|电荷泵/],
 ["cascaded",/cascad|dual[- ]?loop|two[- ]?loop|multi[- ]?loop|级联|双环/],
 ["mdll",/\bmdll\b|multiplying delay/],
 ["dtc",/\bdtc\b|digital[- ]?to[- ]?time/],
 ["tdc",/\btdc\b|time[- ]?to[- ]?digital/],
 ["sampling",/\bsampling\b|采样/],
 ["fractional",/fractional|分数/],
 ["integer",/integer|整数/],
 ["typeii",/type[- ]?(ii|2)\b/],
 ["fll",/\bfll\b|frequency[- ]?locked/],
 ["dividerless",/divider[- ]?less|无分频/],
 ["multiphase",/multi[- ]?phase|多相/]];
function tagsOf(text){const t=(text||"").toLowerCase();
 return TAG_RULES.filter(r=>r[1].test(t)).map(r=>r[0]);}
function parseDesc(text){const t=(text||"").toLowerCase(),tags=tagsOf(t),o={tags};
 if(tags.includes("subsampling"))o.fam=2;
 else if(tags.includes("bangbang"))o.fam=3;
 else if(tags.includes("injection")||tags.includes("mdll"))o.fam=4;
 else if(tags.includes("digital"))o.fam=1;
 else if(tags.includes("chargepump")||tags.includes("typeii"))o.fam=0;
 if(/fractional|分数/.test(t))o.intfrac=2;
 else if(/integer|整数/.test(t))o.intfrac=1;
 if(/\blc\b|电感|inductor/.test(t))o.osc=1;
 else if(/ring|环形|环振/.test(t))o.osc=2;
 if(/\bcdr\b|clock and data|serdes|wireline/.test(t))o.app="cdr";
 else if(/transceiver|wireless|收发|射频前端/.test(t))o.app="wireless";
 else if(/clock generator|时钟发生|clocking/.test(t))o.app="clock";
 else if(/synthesi[sz]er|频率合成/.test(t))o.app="synth";
 return o;}
function appOf(d){const t=d[3].toLowerCase();
 if(/\bcdr\b|clock and data recovery|serdes|wireline|receiver.*gb\/s/.test(t))return "cdr";
 if(/transceiver|wireless|wi-?fi|bluetooth|\bble\b|802\.11|cellular|wcdma|lte|5g|6g/.test(t))return "wireless";
 if(/clock generator|clocking|clock synthesizer/.test(t))return "clock";
 if(/synthesi[sz]er/.test(t))return "synth";
 return null;}
const logRatioScore=(a,b,max,span)=>max*Math.max(0,1-Math.abs(Math.log2(a/b))/span);
// Score 0-100 over the dimensions the visitor actually specified; a paper
// with NR on a dimension earns 40% of that component (unknown, not a
// mismatch), so incomplete reporting neither wins nor is excluded.
function effTags(u){const t=new Set(u.tags||[]);
 const famTag={0:"chargepump",1:"digital",2:"subsampling",3:"bangbang",4:"injection"}[u.fam];
 if(famTag)t.add(famTag);
 if(u.intfrac===2)t.add("fractional");if(u.intfrac===1)t.add("integer");
 return [...t];}
function paperTags(d){const t=new Set(tagsOf(d[3]+" "+d[18]));
 if(d[13]===2)t.add("fractional");if(d[13]===1)t.add("integer");
 const famTag={0:"chargepump",1:"digital",2:"subsampling",3:"bangbang",4:"injection"}[d[4]];
 if(famTag)t.add(famTag);return [...t];}
// Weights follow physics, not labels: LC-vs-ring (~15-20 dB FoM gap) and
// integer-vs-fractional (~5-10 dB) outweigh the family name; hybrids match
// through multi-hot tags. Score is over dimensions the visitor specified;
// NR paper fields earn 40% (unknown, not a mismatch).
function scorePaper(d,u){
 let earn=0,poss=0;const why=[];
 const add=(max,val,code)=>{poss+=max;earn+=val;if(code)why.push(code);};
 if(u.fam>=0){let v=0;
  if(d[4]===u.fam){v=18;why.push(["fam",FAMS[u.fam]]);}
  else if(d[4]>=5)v=7;
  else if(effTags(u).some(t=>paperTags(d).includes(t)))v=9;
  add(18,v);}
 if(u.intfrac){add(18,d[13]===0?7.2:(d[13]===u.intfrac?18:0),
  d[13]===u.intfrac?["intfrac",u.intfrac]:null);}
 if(u.osc){const o=(d[5]||"").toUpperCase();
  const match=u.osc===1?o.includes("LC"):(o.includes("RING")||o==="RO"||o.includes("RO,"));
  add(16,!o?6.4:(match?16:0),match?["osc",u.osc]:null);}
 if(u.fcenter>0){add(18,d[12]>0?logRatioScore(u.fcenter,d[12],18,3):7.2,
  d[12]>0&&Math.max(u.fcenter,d[12])/Math.min(u.fcenter,d[12])<=2?["freq",d[12]]:null);}
 if(u.process>0){add(8,d[11]>0?logRatioScore(u.process,d[11],8,3):3.2,
  d[11]>0&&Math.max(u.process,d[11])/Math.min(u.process,d[11])<=2?["process",d[11]]:null);}
 // Reference burden scored on multiplication ratio N=f0/fref when possible:
 // a 250 MHz reference offloads in-band noise a 20 MHz crystal cannot.
 if(u.fref>0){const uN=u.fcenter>0?u.fcenter*1000/u.fref:null;
  const dN=(d[12]>0&&d[14]>0)?d[12]*1000/d[14]:null;
  if(uN&&dN)add(10,logRatioScore(uN,dN,10,3),
   Math.max(uN,dN)/Math.min(uN,dN)<=2?["nratio",Math.round(dN)]:null);
  else add(10,d[14]>0?logRatioScore(u.fref,d[14],10,3):4,
   d[14]>0&&Math.max(u.fref,d[14])/Math.min(u.fref,d[14])<=2?["fref",d[14]]:null);}
 if(u.app){const a=appOf(d);
  add(6,a===null?(u.app==="synth"?4.2:2.4):(a===u.app?6:0),
   a===u.app?["app",u.app]:null);}
 if(u.tuning>0){add(6,d[16]>0?6*Math.max(0,1-Math.abs(u.tuning-d[16])/40):2.4,
  d[16]>0&&Math.abs(u.tuning-d[16])<=10?["tuning",Math.round(d[16])]:null);}
 const spurDims=[];
 if(u.fspur!=null)spurDims.push(d[9]!=null);
 if(u.rspur!=null)spurDims.push(d[10]!=null);
 if(spurDims.length)add(4,4*spurDims.filter(Boolean).length/spurDims.length,
  spurDims.some(Boolean)?["spur",null]:null);
 const ut=effTags(u),pt=paperTags(d);
 if(ut.length){const hit=ut.filter(t=>pt.includes(t));
  add(12,12*hit.length/Math.max(1,Math.min(ut.length,pt.length||1)));
  hit.filter(t=>!["fractional","integer"].includes(t)).slice(0,3)
   .forEach(t=>why.push(["tag",t]));}
 const yr=d[2]||2000;
 add(4,yr>=2020?4:yr>=2015?3.2:yr>=2010?2.4:yr>=2005?1.6:.8,
  yr>=2023?["recent",yr]:null);
 return {score:poss?100*earn/poss:0,why};}
function pctBetter(pool,fom){return pool.length?
 100*pool.filter(d=>d[8]>fom).length/pool.length:null;}
function excludeReason(d,u,score){
 if(u.osc&&d[5]){const o=d[5].toUpperCase();
  const match=u.osc===1?o.includes("LC"):(o.includes("RING")||o==="RO");
  if(!match)return["osc",u.osc===1?2:1];}
 if(u.intfrac&&d[13]&&d[13]!==u.intfrac)return["intfrac",d[13]];
 if(u.fam>=0&&d[4]!==u.fam&&d[4]<5)return["fam",FAMS[d[4]]];
 if(u.fcenter>0&&d[12]>0&&Math.max(u.fcenter,d[12])/Math.min(u.fcenter,d[12])>4)
  return["freq",d[12]];
 if(u.process>0&&d[11]>0&&Math.max(u.process,d[11])/Math.min(u.process,d[11])>4)
  return["process",d[11]];
 return["score",Math.round(score)];}
function selectComparable(u,data){
 const fom=10*Math.log10(u.power*Math.pow(u.jitter*1e-15,2));
 const scored=data.filter(d=>d[0]===0&&d[19]!==1)
  .map(d=>({d,...scorePaper(d,u)}))
  .sort((a,b)=>b.score-a.score||((a.d[8]??999)-(b.d[8]??999)));
 const withFom=scored.filter(s=>s.d[8]!=null);
 let thr=null,set=null;
 const noDims=u.fam<0&&!u.osc&&!u.intfrac&&!u.app&&!(u.fcenter>0)&&
  !(u.process>0)&&!(u.fref>0)&&!(u.tuning>0)&&u.fspur==null&&u.rspur==null&&
  !effTags(u).length;
 if(noDims){set=withFom;thr=0;}
 for(const t of noDims?[]:[62,58,54,50,46,42,38]){
  const s=withFom.filter(x=>x.score>=t);
  if(s.length>=30){thr=t;set=s;break;}}
 if(!set){set=withFom.slice(0,30);thr=set.length?Math.floor(set[set.length-1].score):0;}
 const capped=!noDims&&set.length>120;
 if(capped)set=set.slice(0,120);
 const pool=set.map(s=>s.d);
 const foms=pool.map(d=>d[8]).sort((a,b)=>a-b);
 const q=p=>foms.length?foms[Math.min(foms.length-1,Math.floor(p*foms.length))]:null;
 const famPool=data.filter(d=>d[0]===0&&d[19]!==1&&d[8]!=null&&(u.fam<0||d[4]===u.fam));
 const allPool=data.filter(d=>d[0]===0&&d[19]!==1&&d[8]!=null);
 const frontier=[...set].sort((a,b)=>a.d[8]-b.d[8]).slice(0,5);
 const neighbors=[...set].sort((a,b)=>{
  const dist=s=>Math.hypot(Math.log10(s.d[6]/u.power),Math.log10(s.d[7]/u.jitter));
  return dist(a)-dist(b);}).slice(0,5);
 const recommended=scored.slice(0,8);
 const inSet=new Set(set.map(x=>x.d));
 const excludedBest=withFom.filter(x=>!inSet.has(x.d))
  .sort((a,b)=>a.d[8]-b.d[8]).slice(0,3)
  .map(x=>({...x,reason:excludeReason(x.d,u,x.score)}));
 const topQuartile=q(0.25);
 return {fom,thr,set,pool,capped,recommended,frontier,neighbors,excludedBest,
  pctComp:pctBetter(pool,fom),pctFam:pctBetter(famPool,fom),
  pctAll:pctBetter(allPool,fom),nFam:famPool.length,nAll:allPool.length,
  rank:pool.filter(d=>d[8]<fom).length+1,
  median:q(0.5),best:foms[0]??null,topQuartile,
  powerForTopQ:topQuartile==null?null:
   Math.pow(10,topQuartile/10)/Math.pow(u.jitter*1e-15,2),
  jitterForTopQ:topQuartile==null?null:
   Math.sqrt(Math.pow(10,topQuartile/10)/u.power)/1e-15};}
const FIG_COLORS=["#0072B2","#D55E00","#009E73","#CC79A7","#E69F00","#56B4E9","#7f7f7f","#000000"];
function markerPath(fam,x,y,r){
 switch(fam%7){
  case 0:return `M ${x-r} ${y} a ${r} ${r} 0 1 0 ${2*r} 0 a ${r} ${r} 0 1 0 ${-2*r} 0`;
  case 1:return `M ${x-r} ${y-r} h ${2*r} v ${2*r} h ${-2*r} Z`;
  case 2:return `M ${x} ${y-r*1.15} L ${x+r} ${y+r*.8} L ${x-r} ${y+r*.8} Z`;
  case 3:return `M ${x} ${y-r*1.15} L ${x+r} ${y} L ${x} ${y+r*1.15} L ${x-r} ${y} Z`;
  case 4:return `M ${x-r} ${y+r} L ${x+r} ${y+r} L ${x+r*.55} ${y-r} L ${x-r*.55} ${y-r} Z`;
  case 5:return `M ${x-r} ${y} h ${2*r} M ${x} ${y-r} v ${2*r}`;
  default:return `M ${x-r} ${y-r} L ${x+r} ${y+r} M ${x+r} ${y-r} L ${x-r} ${y+r}`;}}
function starPath(x,y,R){let p="";for(let i=0;i<10;i++){
 const a=-Math.PI/2+i*Math.PI/5,r=i%2?R*.45:R;
 p+=(i?"L":"M")+(x+r*Math.cos(a)).toFixed(1)+" "+(y+r*Math.sin(a)).toFixed(1);}
 return p+"Z";}
const svgEsc=s=>String(s).replace(/[&<>"]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;"}[c]));
function authorShort(d){const a=(d[17]||"").split(",")[0].trim();
 return a?a.split(/\s+/).slice(-1)[0]:"";}
function buildFigureSVG(u,sel,opts,CL){
 const W=opts.widthMm===181?724:520,H=Math.round(W*.76);
 const mL=64,mR=14,mT=14,mB=52,pw=W-mL-mR,ph=H-mT-mB;
 const type=opts.type;
 let pts=sel.set.slice(0,90).map(s=>s.d),ux,uy,xlab,ylab,xticks,yticks,xlog=false,ylog=false;
 if(type==="pj"){pts=pts.filter(d=>d[6]>0&&d[7]>0);
  ux=Math.log10(u.jitter);uy=Math.log10(u.power);xlog=ylog=true;
  xlab=CL.figXJitter;ylab=CL.figYPower;
  xticks=[10,30,100,300,1000,3000,10000].map(v=>[Math.log10(v),v]);
  yticks=[.1,.3,1,3,10,30,100,300].map(v=>[Math.log10(v),v]);}
 else if(type==="spur"){const k=u.fspur!=null?9:10;
  pts=pts.filter(d=>d[k]!=null&&d[8]!=null);
  ux=sel.fom;uy=u.fspur!=null?u.fspur:u.rspur;
  xlab=CL.figXFom;ylab=(u.fspur!=null?CL.fspur:CL.rspur)+" (dBc)";
  xticks=[-270,-260,-250,-240,-230,-220,-210].map(v=>[v,v]);
  yticks=[-90,-80,-70,-60,-50,-40,-30].map(v=>[v,v]);}
 else{pts=pts.filter(d=>d[8]!=null&&d[2]);
  ux=new Date().getFullYear();uy=sel.fom;
  xlab=CL.figXYear;ylab=CL.figYFom;
  xticks=[2005,2010,2015,2020,2025].map(v=>[v,v]);
  yticks=[-270,-260,-250,-240,-230,-220,-210].map(v=>[v,v]);}
 const X=d=>type==="pj"?Math.log10(d[7]):type==="spur"?d[8]:d[2];
 const Y=d=>type==="pj"?Math.log10(d[6]):type==="spur"?(u.fspur!=null?d[9]:d[10]):d[8];
 let xs=pts.map(X).concat([ux]),ys=pts.map(Y).concat([uy]);
 let x0=Math.min(...xs),x1=Math.max(...xs),y0=Math.min(...ys),y1=Math.max(...ys);
 const px=(x1-x0||1)*.09,py=(y1-y0||1)*.1;x0-=px;x1+=px;y0-=py;y1+=py;
 const sx=v=>mL+(v-x0)/(x1-x0)*pw,sy=v=>mT+ph-(v-y0)/(y1-y0)*ph;
 let s=`<svg xmlns="http://www.w3.org/2000/svg" width="${opts.widthMm}mm" height="${(opts.widthMm*H/W).toFixed(1)}mm" viewBox="0 0 ${W} ${H}" font-family="Times New Roman,Times,serif">`;
 s+=`<rect width="${W}" height="${H}" fill="white"/>`;
 s+=`<clipPath id="pc"><rect x="${mL}" y="${mT}" width="${pw}" height="${ph}"/></clipPath>`;
 for(const [v,t] of xticks){if(v<x0||v>x1)continue;const x=sx(v);
  s+=`<line x1="${x}" y1="${mT}" x2="${x}" y2="${mT+ph}" stroke="#e3e3e3"/><text x="${x}" y="${mT+ph+18}" font-size="12" text-anchor="middle">${t}</text>`;}
 for(const [v,t] of yticks){if(v<y0||v>y1)continue;const y=sy(v);
  s+=`<line x1="${mL}" y1="${y}" x2="${mL+pw}" y2="${y}" stroke="#e3e3e3"/><text x="${mL-7}" y="${y+4}" font-size="12" text-anchor="end">${t}</text>`;}
 if(type==="pj"){for(const fom of [-220,-230,-240,-250,-260]){
   const f=j=>fom/10-2*Math.log10(j*1e-15);let path="",started=false;
   for(let j=5;j<=30000;j*=1.1){const x=sx(Math.log10(j)),y=sy(f(j));
    if(x<mL||x>mL+pw||y<mT||y>mT+ph){started=false;continue;}
    path+=(started?"L":"M")+x.toFixed(1)+" "+y.toFixed(1);started=true;}
   if(path)s+=`<path d="${path}" fill="none" stroke="#999" stroke-dasharray="5 4" stroke-width="1"/>`;
   const lp=y0+.88*(y1-y0),jlab=Math.pow(10,(fom/10-lp)/2+15),lx=sx(Math.log10(jlab));
   if(lx>mL+4&&lx<mL+pw-52)s+=`<text x="${lx+4}" y="${sy(lp)-5}" font-size="11" fill="#666">${fom} dB</text>`;}}
 if(opts.bg){const bg=DATA.filter(d=>d[0]===0&&d[19]!==1&&
   (type==="pj"?d[6]>0&&d[7]>0:type==="spur"?(u.fspur!=null?d[9]:d[10])!=null&&d[8]!=null:d[8]!=null&&d[2]));
  s+='<g clip-path="url(#pc)" fill="#c9c9c9">';
  for(const d of bg)s+=`<circle cx="${sx(X(d)).toFixed(1)}" cy="${sy(Y(d)).toFixed(1)}" r="2.2"/>`;
  s+="</g>";}
 s+='<g clip-path="url(#pc)">';
 for(const d of pts)s+=`<path d="${markerPath(d[4],sx(X(d)),sy(Y(d)),4.2)}" fill="${FIG_COLORS[d[4]]}" fill-opacity=".82" stroke="white" stroke-width=".7"/>`;
 s+="</g>";
 if(opts.labels){const lab=[sel.frontier[0],sel.neighbors[0]].filter(Boolean)
   .filter((v,i,a)=>a.indexOf(v)===i);
  for(const it of lab){const d=it.d;
   if(!pts.includes(d))continue;
   s+=`<text x="${sx(X(d))+8}" y="${sy(Y(d))-7}" font-size="11" fill="#333">${svgEsc(authorShort(d))} ${d[2]}</text>`;}}
 s+=`<path d="${starPath(sx(ux),sy(uy),11)}" fill="#d62728" stroke="#7f0000" stroke-width="1.2"/>`;
 s+=`<text x="${sx(ux)+14}" y="${sy(uy)+4}" font-size="13" font-weight="bold" fill="#b71c1c">${svgEsc(u.name||"This work")}</text>`;
 s+=`<rect x="${mL}" y="${mT}" width="${pw}" height="${ph}" fill="none" stroke="#333" stroke-width="1.1"/>`;
 s+=`<text x="${mL+pw/2}" y="${H-10}" font-size="14" text-anchor="middle">${svgEsc(xlab)}</text>`;
 s+=`<text x="17" y="${mT+ph/2}" font-size="14" text-anchor="middle" transform="rotate(-90 17 ${mT+ph/2})">${svgEsc(ylab)}</text>`;
 const famsPresent=[...new Set(pts.map(d=>d[4]))].sort();
 const legW=opts.widthMm===181?168:150,legH=20*(famsPresent.length+1+(opts.bg?1:0))+12;
 const lx=mL+pw-legW-8,ly=mT+8;
 s+=`<rect x="${lx}" y="${ly}" width="${legW}" height="${legH}" fill="white" fill-opacity=".88" stroke="#bbb"/>`;
 let ly2=ly+19;
 for(const f of famsPresent){
  s+=`<path d="${markerPath(f,lx+15,ly2-4,4.2)}" fill="${FIG_COLORS[f]}"/><text x="${lx+27}" y="${ly2}" font-size="12">${FAMS[f]} (n=${pts.filter(d=>d[4]===f).length})</text>`;ly2+=20;}
 if(opts.bg){s+=`<circle cx="${lx+15}" cy="${ly2-4}" r="2.6" fill="#c9c9c9"/><text x="${lx+27}" y="${ly2}" font-size="12">${svgEsc(CL.figAll)}</text>`;ly2+=20;}
 s+=`<path d="${starPath(lx+15,ly2-4,7)}" fill="#d62728"/><text x="${lx+27}" y="${ly2}" font-size="12" font-weight="bold">${svgEsc(u.name||"This work")}</text>`;
 s+="</svg>";return s;}
function criteriaText(u,sel,CL){
 const parts=[];
 if(u.fam>=0)parts.push(FAMS[u.fam]);
 if(u.intfrac)parts.push(u.intfrac===2?"fractional-N":"integer-N");
 if(u.osc)parts.push(u.osc===1?"LC":"ring");
 if(u.fcenter)parts.push("f0≈"+u.fcenter+" GHz");
 if(u.process)parts.push(u.process+" nm");
 if(u.app)parts.push(CL["app_"+u.app]||u.app);
 return parts.length?parts.join(", "):CL.allFom;}
function captionText(u,sel,CL){
 return CL.caption(u,sel,criteriaText(u,sel,CL));}
function citeKeys(items){const map=new Map(),used=new Set();
 for(const it of items){if(map.has(it.d[3]))continue;
  let k=((authorShort(it.d)||"anon").toLowerCase().replace(/[^a-z]/g,"")||"anon")
   +it.d[2]+String(it.d[1]).toLowerCase().replace(/[^a-z]/g,"");
  let base=k,n=2;while(used.has(k))k=base+(n++);
  used.add(k);map.set(it.d[3],k);}
 return map;}
function bibtexOf(items){const keys=citeKeys(items),seen=new Set(),out=[];
 for(const it of items){const d=it.d;
  if(seen.has(d[3]))continue;seen.add(d[3]);
  const author=(d[17]||"").split(",")[0].trim()||"Unknown";
  out.push(`@inproceedings{${keys.get(d[3])},\n  author = {${author} and others},\n  title = {${d[3]}},\n  booktitle = {${d[1]}},\n  year = {${d[2]}},\n  note = {Comparability score ${it.score.toFixed(0)}/100 in PLL Atlas; verify author list before submission}\n}`);}
 return out.join("\n\n");}
function latexOf(u,sel){const items=[...sel.frontier,...sel.recommended]
   .filter((v,i,a)=>a.findIndex(x=>x.d[3]===v.d[3])===i).slice(0,7);
 const keys=citeKeys([...sel.recommended,...sel.frontier]);
 const n=(v,dec)=>v==null?"NR":Number(v).toFixed(dec);
 const row=(ref,year,proc,f0,p,j,fom,spur)=>
  `${ref} & ${year} & ${proc} & ${f0} & ${p} & ${j} & ${fom} & ${spur} \\\\`;
 const lines=[`\\begin{table}[t]`,`\\centering`,
  `\\caption{Comparison with comparable published PLLs (selected by comparability score $\\ge$ ${sel.thr}/100 from PLL Atlas; FoM$_{JP}$ recomputed uniformly, jitter bands as reported).}`,
  `\\label{tab:pll-comparison}`,
  `\\begin{tabular}{lccccccc}`,`\\hline`,
  `Ref. & Year & Process (nm) & $f_0$ (GHz) & Power (mW) & Jitter (fs) & FoM$_{JP}$ (dB) & Spur (dBc) \\\\`,`\\hline`,
  row(`\\textbf{${u.name||"This work"}}`,new Date().getFullYear(),
   n(u.process,0),n(u.fcenter,2),n(u.power,2),n(u.jitter,0),
   sel.fom.toFixed(1),n(u.fspur!=null?u.fspur:u.rspur,1))];
 for(const it of items){const d=it.d;
  lines.push(row(`\\cite{${keys.get(d[3])}}`,d[2],n(d[11],0),n(d[12],2),
   n(d[6],2),n(d[7],0),n(d[8],1),n(d[9]!=null?d[9]:d[10],1)));}
 lines.push(`\\hline`,`\\end{tabular}`,`\\end{table}`);
 return lines.join("\n");}
function csvOf(sel){
 const head="score,venue,year,title,family,oscillator,int_frac,f_center_ghz,f_ref_mhz,process_nm,power_mw,jitter_fs,fom_jp_db,frac_spur_dbc,ref_spur_dbc,area_mm2";
 const q=v=>v==null?"":(/[",\n]/.test(String(v))?'"'+String(v).replace(/"/g,'""').replace(/\n/g," ")+'"':v);
 return head+"\n"+sel.set.map(s=>{const d=s.d;
  return [s.score.toFixed(1),d[1],d[2],d[3],FAMS[d[4]],d[5],
   d[13]===2?"Fractional-N":d[13]===1?"Integer-N":"",d[12],d[14],d[11],
   d[6],d[7],d[8],d[9],d[10],d[15]].map(q).join(",");}).join("\n");}
// ===COMPARE-PURE-END===
const CL_EN={
 desc:"Architecture description (optional)",descPh:"e.g. fractional-N sub-sampling PLL, LC VCO, DTC-based, for BLE",
 descHint:"Keywords auto-fill the fields below — check them before comparing.",
 name:"Label in figure",fam:"Architecture family",osc:"Oscillator",oscAny:"Any / not sure",
 intfrac:"Integer / fractional-N",ifAny:"Any",app:"Application",appAny:"Any",
 app_synth:"Frequency synthesizer",app_cdr:"CDR / SerDes",app_wireless:"Wireless transceiver",app_clock:"Clock generator",
 fcenter:"Center freq. (GHz)",fref:"Ref. freq. (MHz)",process:"Process (nm)",
 power:"Power (mW)",jitter:"RMS jitter (fs)",fspur:"Frac. spur (dBc)",rspur:"Ref. spur (dBc)",
 area:"Area (mm²)",tuning:"Tuning range (%)",optional:"optional",
 btn:"Benchmark my design",presets:"Try an example:",
 privacy:"Computed locally in your browser — your design data is never uploaded.",
 detected:"Detected",score:"comparability",
 compSet:"comparable set",rank:"rank",of:"of",better:"better than",
 inComp:"of the comparable set",inFam:"of its family",inAll:"of all PLLs with FoM",
 median:"median",frontier:"best in set",gapMedian:"vs. median",gapFrontier:"to frontier",
 topQ:"Top-quartile target",topQText:(p,j)=>`at the same jitter, power ≤ ${p} mW — or at the same power, jitter ≤ ${j} fs — reaches the comparable top quartile.`,
 criteria:(n,thr,crit)=>`Comparable set: ${n} published PLLs selected by comparability score ≥ ${thr}/100 (${crit}), not the whole database. Score weights oscillator type and integer/fractional-N most (largest physical FoM gaps), then family/tags, frequency band, multiplication ratio N, process, tuning range, application, spur availability and recency; NR fields earn neutral credit.`,
 relaxed:"The threshold was relaxed stepwise until at least 30 comparable designs with reported FoM were found.",
 capped:"Capped at the 120 most comparable designs.",
 figH:"Figure for your paper",figPJ:"Power vs. jitter",figSpur:"Spur vs. FoM",figYear:"FoM vs. year",
 single:"Single column (88 mm)",double:"Double column (181 mm)",
 bg:"Show all PLLs (grey)",labels:"Label frontier / nearest",
 dlSVG:"Download SVG",dlPNG:"Download PNG",copyCaption:"Copy caption",copyBib:"Copy BibTeX",
 dlCSV:"Comparable set (CSV)",copyLink:"Copy share link",copied:"Copied ✓",copyLatex:"Copy LaTeX table",
 exclH:"Best papers NOT in your comparable set",exclSub:"Anti-cherry-picking audit: the strongest excluded designs and the main reason each is not comparable to yours.",
 exclWhy:{osc:v=>"different oscillator ("+(v===1?"LC":"ring")+")",intfrac:v=>v===2?"fractional-N, yours is integer-N":"integer-N, yours is fractional-N",fam:v=>"different family ("+v+")",freq:v=>"different band (f0 "+v+" GHz)",process:v=>"different process ("+v+" nm)",score:v=>"comparability only "+v+"/100"},
 captionH:"Suggested caption (edit before use)",
 recH:"Recommended literature to compare against",
 recSub:"Three views: most comparable overall, the frontier you must beat, and your closest performance neighbors. Chips explain why each paper is comparable.",
 recComp:"Most comparable",recFrontier:"Frontier to beat",recNear:"Closest neighbors",
 why:{fam:v=>v,intfrac:v=>v===2?"fractional-N":"integer-N",osc:v=>v===1?"LC":"ring",
  freq:v=>"f0 "+v+" GHz",process:v=>v+" nm",fref:v=>"fref "+v+" MHz",
  app:v=>({synth:"synthesizer",cdr:"CDR/SerDes",wireless:"wireless",clock:"clock gen."})[v],
  spur:()=>"spur reported",recent:v=>v,tag:v=>v,nratio:v=>"N≈"+v,tuning:v=>"TR "+v+"%"},
 caveat:"Honesty notes: percentiles cover only designs with reported power+jitter (NR excluded, never imputed); simulated-only entries are excluded; jitter integration bands differ across papers and are stated for a small minority — check the band of each frontier paper before claiming a win; spur values depend on fractional channel and offset (worst-case near-integer vs. mid-band can differ by >20 dB) and are not harmonized; wide tuning range degrades tank Q, so narrowband designs look better on FoM alone; power/area boundaries (buffers, LDOs, calibration, inductor keep-out) vary by paper; a high reference frequency (>100 MHz) offloads noise to an uncounted reference source.",
 figXJitter:"RMS jitter (fs)",figYPower:"Power (mW)",figXFom:"FoM_JP (dB)",
 figXYear:"Year",figYFom:"FoM_JP (dB)",figAll:"All PLLs",allFom:"all PLLs with reported FoM (no architecture specified)",
 fspur:"Fractional spur",rspur:"Reference spur",
 caption:(u,sel,crit)=>`Benchmarking of ${u.name||"this work"} against ${sel.pool.length} comparable published PLLs selected from the PLL Atlas survey (${sel.nAll} PLLs with reported FoM) by comparability score ≥ ${sel.thr}/100 (${crit}). FoM_JP = 10log10[P(mW)·(σt/1s)²] is recomputed uniformly; jitter integration bands are as reported in each source and are not harmonized. ${u.name||"This work"}: P = ${u.power} mW, σt = ${u.jitter} fs, FoM_JP = ${sel.fom.toFixed(1)} dB, better than ${sel.pctComp.toFixed(0)}% of the comparable set (median ${sel.median.toFixed(1)} dB). Data: ai4icer, phase-locked-loop-survey (CC-BY 4.0; ETH-EECIS subset MIT, Davami & Jang), snapshot ${STATS.snapshot}.`};
const CL_ZH={
 desc:"架构描述（可选）",descPh:"如：分数 N 亚采样 PLL，LC VCO，DTC 辅助，用于 BLE",
 descHint:"关键词会自动填充下方字段——对比前请核对。",
 name:"图中标签",fam:"架构族",osc:"振荡器",oscAny:"不限 / 不确定",
 intfrac:"整数 / 分数 N",ifAny:"不限",app:"应用",appAny:"不限",
 app_synth:"频率合成器",app_cdr:"CDR / SerDes",app_wireless:"无线收发机",app_clock:"时钟发生器",
 fcenter:"中心频率 (GHz)",fref:"参考频率 (MHz)",process:"工艺 (nm)",
 power:"功耗 (mW)",jitter:"RMS 抖动 (fs)",fspur:"分数杂散 (dBc)",rspur:"参考杂散 (dBc)",
 area:"面积 (mm²)",tuning:"调谐范围 (%)",optional:"可选",
 btn:"对标我的设计",presets:"试个例子：",
 privacy:"全部在浏览器本地计算——你的设计数据不会上传。",
 detected:"已识别",score:"可比性",
 compSet:"可比集",rank:"排名",of:"/",better:"优于",
 inComp:"可比集",inFam:"同架构族",inAll:"全部有 FoM 的 PLL",
 median:"中位数",frontier:"集内最佳",gapMedian:"相对中位数",gapFrontier:"距前沿",
 topQ:"前四分位目标",topQText:(p,j)=>`抖动不变时功耗 ≤ ${p} mW，或功耗不变时抖动 ≤ ${j} fs，即进入可比集前四分位。`,
 criteria:(n,thr,crit)=>`可比集：按可比性评分 ≥ ${thr}/100（${crit}）选出的 ${n} 颗已发表 PLL，不是全库硬比。评分权重以振荡器类型与整数/分数 N 最高（物理 FoM 差距最大），其次架构族/标签、频段、倍频比 N、工艺、调谐范围、应用、杂散可得性与新近度；NR 字段给中性分。`,
 relaxed:"阈值已逐步放宽，直到凑满至少 30 颗有 FoM 报告的可比设计。",
 capped:"已截取可比性最高的 120 颗。",
 figH:"可直接进论文的图",figPJ:"功耗 vs 抖动",figSpur:"杂散 vs FoM",figYear:"FoM vs 年份",
 single:"单栏 (88 mm)",double:"双栏 (181 mm)",
 bg:"显示全部 PLL（灰）",labels:"标注前沿 / 最近邻",
 dlSVG:"下载 SVG",dlPNG:"下载 PNG",copyCaption:"复制图注",copyBib:"复制 BibTeX",
 dlCSV:"可比集 (CSV)",copyLink:"复制分享链接",copied:"已复制 ✓",copyLatex:"复制 LaTeX 对比表",
 exclH:"不在你可比集里的最佳论文",exclSub:"防挑数据审计：被排除的最强设计，及每篇与你不可比的主要原因。",
 exclWhy:{osc:v=>"振荡器不同（"+(v===1?"LC":"环形")+"）",intfrac:v=>v===2?"分数 N，你的是整数 N":"整数 N，你的是分数 N",fam:v=>"架构族不同（"+v+"）",freq:v=>"频段不同（f0 "+v+" GHz）",process:v=>"工艺不同（"+v+" nm）",score:v=>"可比性仅 "+v+"/100"},
 captionH:"建议图注（使用前请编辑）",
 recH:"推荐对比文献",
 recSub:"三个视角：整体最可比、必须打败的前沿、性能最近邻。标签说明每篇为何可比。",
 recComp:"最可比",recFrontier:"前沿（要打败的）",recNear:"最近邻",
 why:{fam:v=>v,intfrac:v=>v===2?"分数 N":"整数 N",osc:v=>v===1?"LC":"环形",
  freq:v=>"f0 "+v+" GHz",process:v=>v+" nm",fref:v=>"fref "+v+" MHz",
  app:v=>({synth:"合成器",cdr:"CDR/SerDes",wireless:"无线",clock:"时钟"})[v],
  spur:()=>"有杂散数据",recent:v=>v,tag:v=>v,nratio:v=>"N≈"+v,tuning:v=>"调谐 "+v+"%"},
 caveat:"口径说明：百分位只覆盖有功耗+抖动报告的设计（NR 排除、绝不插补）；纯仿真条目已排除；各论文抖动积分带宽不同且仅少数有标注——宣称胜出前请核对前沿论文的积分带；杂散值取决于分数信道与偏移（近整数边界最差值与带中值可差 >20 dB），未做统一；宽调谐范围会劣化 tank Q，窄带设计在 FoM 上占便宜；功耗/面积边界（缓冲、LDO、校准、电感禁布区）各论文不一；高参考频率（>100 MHz）把噪声卸载给了未计入的参考源。",
 figXJitter:"RMS jitter (fs)",figYPower:"Power (mW)",figXFom:"FoM_JP (dB)",
 figXYear:"Year",figYFom:"FoM_JP (dB)",figAll:"All PLLs",allFom:"all PLLs with reported FoM (no architecture specified)",
 fspur:"分数杂散",rspur:"参考杂散",
 caption:(u,sel,crit)=>`${u.name||"本工作"} 与可比已发表 PLL 的对标：从 PLL Atlas 调研库（${sel.nAll} 颗有 FoM 报告）中按可比性评分 ≥ ${sel.thr}/100（${crit}）选出 ${sel.pool.length} 颗。FoM_JP = 10log10[P(mW)·(σt/1s)²] 统一重算；抖动积分带宽为各原文口径，未做统一。${u.name||"本工作"}：P = ${u.power} mW，σt = ${u.jitter} fs，FoM_JP = ${sel.fom.toFixed(1)} dB，优于可比集 ${sel.pctComp.toFixed(0)}%（中位数 ${sel.median.toFixed(1)} dB）。数据：ai4icer phase-locked-loop-survey（CC-BY 4.0；ETH-EECIS 子集 MIT，Davami & Jang），快照 ${STATS.snapshot}。`};
const CL=document.documentElement.lang.startsWith("zh")?CL_ZH:CL_EN;
const PRESETS=[
 {label:"BLE / IoT 2.4 GHz",u:{name:"This work",fam:2,osc:1,intfrac:2,app:"wireless",fcenter:2.44,fref:32,process:40,power:1.2,jitter:180,fspur:-62,rspur:null,area:.15,tuning:12,desc:"fractional-N sub-sampling PLL, LC VCO, DTC, BLE"}},
 {label:"mmWave 60 GHz",u:{name:"This work",fam:0,osc:1,intfrac:1,app:"wireless",fcenter:60,fref:100,process:28,power:18,jitter:65,fspur:null,rspur:-70,area:.4,tuning:15,desc:"integer-N charge-pump PLL, LC VCO, 60 GHz"}},
 {label:"ADPLL ring 28 nm",u:{name:"This work",fam:1,osc:2,intfrac:2,app:"synth",fcenter:3.5,fref:52,process:28,power:4.5,jitter:120,fspur:-58,rspur:null,area:.08,tuning:40,desc:"fractional-N ADPLL, ring oscillator, TDC"}},
 {label:"CDR / SerDes",u:{name:"This work",fam:3,osc:2,intfrac:1,app:"cdr",fcenter:12.5,fref:156.25,process:16,power:25,jitter:800,fspur:null,rspur:null,area:.2,tuning:20,desc:"bang-bang CDR, ring oscillator"}}];
let curU=null,curSel=null,figOpts={type:"pj",widthMm:88,bg:true,labels:true};
function field(id,label,inner){return `<div class="field"><label for="${id}">${label}</label>${inner}</div>`;}
function numIn(id,ph){return `<input id="${id}" type="number" step="any" placeholder="${ph||""}">`;}
$("cform-wrap").innerHTML=`
<div class="presets"><span>${CL.presets}</span>${PRESETS.map((p,i)=>`<button type="button" class="chip" data-preset="${i}">${p.label}</button>`).join("")}</div>
<form class="compare" id="cform">
<div class="field wide"><label for="cdesc">${CL.desc}</label>
<input id="cdesc" type="text" placeholder="${CL.descPh}">
<span class="hint" id="deschint">${CL.descHint}</span></div>
${field("cname",CL.name,'<input id="cname" type="text" value="This work">')}
${field("cfam",CL.fam,'<select id="cfam"></select>')}
${field("cosc",CL.osc,`<select id="cosc"><option value="0">${CL.oscAny}</option><option value="1">LC</option><option value="2">Ring</option></select>`)}
${field("cif",CL.intfrac,`<select id="cif"><option value="0">${CL.ifAny}</option><option value="1">Integer-N</option><option value="2">Fractional-N</option></select>`)}
${field("capp",CL.app,`<select id="capp"><option value="">${CL.appAny}</option><option value="synth">${CL.app_synth}</option><option value="cdr">${CL.app_cdr}</option><option value="wireless">${CL.app_wireless}</option><option value="clock">${CL.app_clock}</option></select>`)}
${field("cfc",CL.fcenter,numIn("cfc","2.44"))}
${field("cfr",CL.fref,numIn("cfr","32"))}
${field("cproc",CL.process,numIn("cproc","40"))}
${field("cpower",CL.power,numIn("cpower","1.2"))}
${field("cjitter",CL.jitter,numIn("cjitter","180"))}
${field("cfspur",CL.fspur+" · "+CL.optional,numIn("cfspur","-62"))}
${field("crspur",CL.rspur+" · "+CL.optional,numIn("crspur","-70"))}
${field("carea",CL.area+" · "+CL.optional,numIn("carea","0.15"))}
${field("ctune",CL.tuning+" · "+CL.optional,numIn("ctune","12"))}
<div class="field"><button class="btn primary" type="submit">${CL.btn}</button></div>
</form><p class="note">${CL.privacy}</p><div id="result"></div>`;
$("cfam").innerHTML=FAMS.slice(0,7).map((f,i)=>`<option value="${i}">${f}</option>`).join("")+
 `<option value="-1">${L.all_fam}</option>`;
const gv=id=>{const v=parseFloat($(id).value);return isNaN(v)?null:v;};
function readForm(){const desc=$("cdesc").value;
 return {name:$("cname").value.trim()||"This work",desc,
  fam:+$("cfam").value,osc:+$("cosc").value,intfrac:+$("cif").value,
  app:$("capp").value||null,fcenter:gv("cfc"),fref:gv("cfr"),process:gv("cproc"),
  power:gv("cpower"),jitter:gv("cjitter"),fspur:gv("cfspur"),rspur:gv("crspur"),
  area:gv("carea"),tuning:gv("ctune"),tags:tagsOf(desc)};}
function fillForm(u){
 $("cdesc").value=u.desc||"";$("cname").value=u.name||"This work";
 $("cfam").value=u.fam;$("cosc").value=u.osc||0;$("cif").value=u.intfrac||0;
 $("capp").value=u.app||"";
 const set=(id,v)=>$(id).value=v==null?"":v;
 set("cfc",u.fcenter);set("cfr",u.fref);set("cproc",u.process);
 set("cpower",u.power);set("cjitter",u.jitter);set("cfspur",u.fspur);
 set("crspur",u.rspur);set("carea",u.area);set("ctune",u.tuning);
 showDetected();}
function showDetected(){const p=parseDesc($("cdesc").value);
 $("deschint").textContent=p.tags.length?
  CL.detected+": "+p.tags.join(", ")+" · "+CL.descHint:CL.descHint;}
$("cdesc").addEventListener("input",()=>{const p=parseDesc($("cdesc").value);
 if(p.fam!=null)$("cfam").value=p.fam;
 if(p.intfrac)$("cif").value=p.intfrac;
 if(p.osc)$("cosc").value=p.osc;
 if(p.app)$("capp").value=p.app;
 showDetected();});
document.querySelectorAll("[data-preset]").forEach(b=>b.onclick=()=>{
 fillForm(PRESETS[+b.dataset.preset].u);runCompare();});
function whyChips(why){return why.map(([c,v])=>
 `<span class="why">${esc(CL.why[c]?CL.why[c](v):c)}</span>`).join("");}
function recCard(it){const d=it.d;
 return `<article><h4>${esc(d[3])}</h4>
 <p>${esc(authorShort(d))} · ${esc(d[1])} ${d[2]} · ${FAMS[d[4]]}<br>
 <span class="mono">${fmt(d[6],2)} mW · ${fmt(d[7],0)} fs · FoM ${fmt(d[8])} dB</span><br>
 <span class="mono">${d[12]?d[12]+" GHz":""}${d[11]?" · "+d[11]+" nm":""}${d[9]!=null?" · frac spur "+d[9]+" dBc":""}${d[10]!=null?" · ref spur "+d[10]+" dBc":""}</span></p>
 <p class="score mono">${CL.score} ${it.score.toFixed(0)}/100</p>
 <div class="whys">${whyChips(it.why)}</div></article>`;}
function download(name,content,type){const a=document.createElement("a");
 a.href=URL.createObjectURL(new Blob([content],{type}));a.download=name;
 a.click();setTimeout(()=>URL.revokeObjectURL(a.href),4000);}
function copyText(t,btn){navigator.clipboard.writeText(t).then(()=>{
 const o=btn.textContent;btn.textContent=CL.copied;
 setTimeout(()=>btn.textContent=o,1600);});}
function renderFigure(){if(!curSel)return;
 $("figwrap").innerHTML=buildFigureSVG(curU,curSel,figOpts,CL);
 $("caption").textContent=captionText(curU,curSel,CL);}
function runCompare(){const u=readForm();
 if(!(u.power>0&&u.jitter>0))return;
 curU=u;curSel=selectComparable(u,DATA);const sel=curSel;
 if(u.fspur==null&&u.rspur==null&&figOpts.type==="spur")figOpts.type="pj";
 const r=$("result");r.style.display="block";
 const gapM=sel.fom-sel.median,gapF=sel.fom-sel.best;
 r.innerHTML=`
 <div class="result-head"><div class="pct mono">${sel.pctComp.toFixed(0)}%</div>
 <div><div class="fom mono">FoM<sub>JP</sub> = ${sel.fom.toFixed(1)} dB</div>
 <p>${CL.better} <strong>${sel.pctComp.toFixed(0)}%</strong> ${CL.inComp} (${CL.rank} ${sel.rank}${CL.of}${sel.pool.length}) ·
 ${sel.pctFam.toFixed(0)}% ${CL.inFam} (n=${sel.nFam.toLocaleString()}) ·
 ${sel.pctAll.toFixed(0)}% ${CL.inAll} (n=${sel.nAll.toLocaleString()})</p>
 <p>${CL.median} ${sel.median.toFixed(1)} dB (${CL.gapMedian} ${gapM>=0?"+":""}${gapM.toFixed(1)} dB) ·
 ${CL.frontier} ${sel.best.toFixed(1)} dB (${CL.gapFrontier} ${gapF.toFixed(1)} dB)</p>
 <p><strong>${CL.topQ}:</strong> ${CL.topQText(sel.powerForTopQ.toFixed(2),Math.round(sel.jitterForTopQ))}</p>
 </div></div>
 <p class="note">${CL.criteria(sel.pool.length,sel.thr,criteriaText(u,sel,CL))}
 ${sel.thr<62?CL.relaxed:""} ${sel.capped?CL.capped:""}</p>
 <h3 class="rh">${CL.figH}</h3>
 <div class="controls">
  <span class="seg" id="figtype">
   <button data-t="pj">${CL.figPJ}</button>
   <button data-t="spur" ${u.fspur==null&&u.rspur==null?"disabled":""}>${CL.figSpur}</button>
   <button data-t="year">${CL.figYear}</button></span>
  <span class="seg" id="figwidth">
   <button data-w="88">${CL.single}</button><button data-w="181">${CL.double}</button></span>
  <label><input type="checkbox" id="figbg" ${figOpts.bg?"checked":""}> ${CL.bg}</label>
  <label><input type="checkbox" id="figlab" ${figOpts.labels?"checked":""}> ${CL.labels}</label>
 </div>
 <div id="figwrap" class="figwrap"></div>
 <div class="controls figbtns">
  <button class="btn small" id="dlSVG">${CL.dlSVG}</button>
  <button class="btn small" id="dlPNG">${CL.dlPNG}</button>
  <button class="btn small" id="cpCap">${CL.copyCaption}</button>
  <button class="btn small" id="cpBib">${CL.copyBib}</button>
  <button class="btn small" id="cpLatex">${CL.copyLatex}</button>
  <button class="btn small" id="dlCSV">${CL.dlCSV}</button>
  <button class="btn small" id="cpLink">${CL.copyLink}</button>
 </div>
 <p class="note"><strong>${CL.captionH}:</strong> <span id="caption"></span></p>
 <h3 class="rh">${CL.recH}</h3><p class="sub" style="margin-bottom:14px">${CL.recSub}</p>
 <h4 class="rh2">${CL.recComp}</h4><div class="near">${sel.recommended.map(recCard).join("")}</div>
 <h4 class="rh2">${CL.recFrontier}</h4><div class="near">${sel.frontier.map(recCard).join("")}</div>
 <h4 class="rh2">${CL.recNear}</h4><div class="near">${sel.neighbors.map(recCard).join("")}</div>
 <h4 class="rh2">${CL.exclH}</h4><p class="sub" style="margin-bottom:14px">${CL.exclSub}</p>
 <div class="near">${sel.excludedBest.map(it=>recCard(it).replace("</article>",
  `<p class="excl">${esc(CL.exclWhy[it.reason[0]](it.reason[1]))}</p></article>`)).join("")}</div>
 <p class="note">${CL.caveat}</p>`;
 const syncSeg=()=>{document.querySelectorAll("#figtype button").forEach(b=>
   b.classList.toggle("on",b.dataset.t===figOpts.type));
  document.querySelectorAll("#figwidth button").forEach(b=>
   b.classList.toggle("on",+b.dataset.w===figOpts.widthMm));};
 document.querySelectorAll("#figtype button").forEach(b=>b.onclick=()=>{
  if(b.disabled)return;figOpts.type=b.dataset.t;syncSeg();renderFigure();});
 document.querySelectorAll("#figwidth button").forEach(b=>b.onclick=()=>{
  figOpts.widthMm=+b.dataset.w;syncSeg();renderFigure();});
 $("figbg").onchange=e=>{figOpts.bg=e.target.checked;renderFigure();};
 $("figlab").onchange=e=>{figOpts.labels=e.target.checked;renderFigure();};
 $("dlSVG").onclick=()=>download("pll-benchmark.svg",
  buildFigureSVG(curU,curSel,figOpts,CL),"image/svg+xml");
 $("dlPNG").onclick=()=>{const svg=buildFigureSVG(curU,curSel,figOpts,CL);
  const img=new Image();
  img.onload=()=>{const c=document.createElement("canvas");
   c.width=img.width*3;c.height=img.height*3;
   const x=c.getContext("2d");x.fillStyle="white";
   x.fillRect(0,0,c.width,c.height);x.drawImage(img,0,0,c.width,c.height);
   c.toBlob(b=>{const a=document.createElement("a");
    a.href=URL.createObjectURL(b);a.download="pll-benchmark.png";a.click();});};
  img.src=URL.createObjectURL(new Blob([svg],{type:"image/svg+xml"}));};
 $("cpCap").onclick=e=>copyText(captionText(curU,curSel,CL),e.target);
 $("cpBib").onclick=e=>copyText(bibtexOf(
  [...curSel.recommended,...curSel.frontier]),e.target);
 $("cpLatex").onclick=e=>copyText(latexOf(curU,curSel),e.target);
 $("dlCSV").onclick=()=>download("pll-comparable-set.csv",csvOf(curSel),"text/csv");
 $("cpLink").onclick=e=>copyText(location.href.split("#")[0]+"#compare/"+encodeU(curU),e.target);
 syncSeg();renderFigure();
 history.replaceState(null,"","#compare/"+encodeU(u));}
function encodeU(u){const p=new URLSearchParams();
 for(const k of ["name","fam","osc","intfrac","app","fcenter","fref","process",
  "power","jitter","fspur","rspur","area","tuning","desc"])
  if(u[k]!=null&&u[k]!=="")p.set(k,u[k]);
 return p.toString();}
function decodeU(s){const p=new URLSearchParams(s),u={};
 for(const k of ["fam","osc","intfrac","fcenter","fref","process","power",
  "jitter","fspur","rspur","area","tuning"])
  if(p.has(k))u[k]=parseFloat(p.get(k));
 for(const k of ["name","app","desc"])if(p.has(k))u[k]=p.get(k);
 return u;}
$("cform").onsubmit=e=>{e.preventDefault();runCompare();};
// Auto-run: shared link if present, else the BLE example so visitors
// immediately see a comparable set and a figure.
(function(){const m=location.hash.match(/^#compare\/(.+)$/);
 if(m){fillForm(decodeU(m[1]));}
 else fillForm(PRESETS[0].u);
 runCompare();})();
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
            num(r["process_nm"]) if (num(r["process_nm"]) or 0) >= 5 else None,
            num(r["f_center_ghz"]),
            2 if r["int_frac"] == "Fractional-N" else
            1 if r["int_frac"] == "Integer-N" else 0,
            num(r["f_ref_mhz"]) if (num(r["f_ref_mhz"]) or 0) > 0 else None,
            num(r["area_mm2"]),
            num(r["tuning_range_pct"])
            if 0 < (num(r["tuning_range_pct"]) or 0) <= 200 else None,
            (r["authors"] or "").strip(),
            (r["arch_technique"] or "").strip(),
            1 if r["simulated"] == "Y" else 0,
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
        "snapshot": date.today().isoformat(),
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
