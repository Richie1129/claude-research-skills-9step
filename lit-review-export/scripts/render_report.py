#!/usr/bin/env python3
"""把九步驟的分析結果組成報告，輸出 Markdown / HTML / DOCX / PPTX。

用法：
    python3 render_report.py <workspace> --format md|html|docx|pptx|all [--out-dir DIR] [--name NAME]
    python3 render_report.py <workspace> --format docx,pptx

<workspace> 是 prepare_corpus.py 建的 _litreview 資料夾，裡面要有 steps/01-intake.md … steps/09-so-what.md。
選用檔案：
    report.meta.json     標題、副標、作者、日期、研究問題、語言、AI 工具與模型
    references.md        依 P 代號整理的參考文獻清單（APA 7）；沒有的話改用 inventory.json 的檔名清單
    review-checklist.md  人工檢核清單
報告附錄會自動加上「AI 使用揭露」。
外觀（米白底、深色文字、陶土色重點、Noto Serif TC 字型）由 ../theme/theme.json 決定，四種格式共用；
--theme 可指定另一份同格式的 JSON。

缺少的步驟會在報告中標記「尚未完成」，不會中斷輸出（加 --strict 則缺步驟直接報錯）。
HTML 與 Markdown 只用標準函式庫；DOCX 需要 python-docx，PPTX 需要 python-pptx。
"""
from __future__ import annotations

import argparse
import datetime as _dt
import html
import json
import math
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mdlite import Block, inline_html, inline_runs, parse, plain  # noqa: E402
from steps import STEPS  # noqa: E402
from theme import css_font_stack, load_theme, rgb  # noqa: E402

FORMATS = ["md", "html", "docx", "pptx"]
# 外觀（顏色、字型）放在 ../theme/theme.json，四種格式共用；--theme 可換成另一份
THEME = load_theme()


def font(kind: str = "body") -> str:
    return THEME["fonts"][kind]


# ───────────────────────── 讀取工作區 ─────────────────────────

def load_workspace(ws: Path, strict: bool) -> dict:
    meta = {}
    mp = ws / "report.meta.json"
    if mp.exists():
        meta = json.loads(mp.read_text(encoding="utf-8"))
    inv = {}
    ip = ws / "inventory.json"
    if ip.exists():
        inv = json.loads(ip.read_text(encoding="utf-8"))
    steps = []
    missing = []
    for s in STEPS:
        f = ws / "steps" / s["file"]
        if f.exists() and f.read_text(encoding="utf-8").strip():
            md = f.read_text(encoding="utf-8")
            blocks = normalize(parse(md))
            done = True
        else:
            missing.append(s["n"])
            md = ""
            blocks = [Block("quote", text="此步驟尚未完成。")]
            done = False
        steps.append({**s, "md": md, "blocks": blocks, "done": done})
    if strict and missing:
        raise SystemExit(f"缺少步驟：{missing}（拿掉 --strict 可先輸出未完成的報告）")
    refs_md = ""
    rp = ws / "references.md"
    if rp.exists():
        refs_md = rp.read_text(encoding="utf-8")
    papers = inv.get("papers", [])
    lang = meta.get("language", "zh-TW")
    today = _dt.date.today().isoformat()
    checklist = ""
    cp = ws / "review-checklist.md"
    if cp.exists():
        checklist = cp.read_text(encoding="utf-8")
    appendices = []
    if checklist.strip():
        appendices.append(("人工檢核清單", strip_h1(checklist)))
    appendices.append(("AI 使用揭露", disclosure_md(meta, papers, steps, today)))
    if refs_md.strip():
        appendices.append(("文獻清單", strip_h1(refs_md)))
    else:
        rows = ["| 代號 | 檔名 | 推測標題 |", "|---|---|---|"]
        for p in papers:
            rows.append(f"| {p['id']} | {p['file'].replace('|', '/')} | {p.get('title_guess', '').replace('|', '/')} |")
        appendices.append(("文獻清單", "\n".join(rows)))
    letters = "ABCDEFG"
    appendices = [{"id": f"appendix-{letters[i].lower()}", "title": f"附錄 {letters[i]}：{t}",
                   "md": m, "blocks": normalize(parse(m))} for i, (t, m) in enumerate(appendices)]
    return {
        "title": meta.get("title") or ("文獻分析報告：九步驟" if lang.startswith("zh") else "Literature Analysis Report"),
        "subtitle": meta.get("subtitle", "依九個提示完成的 AI 輔助文獻分析" if lang.startswith("zh") else "AI-assisted literature analysis in nine steps"),
        "author": meta.get("author", ""),
        "date": meta.get("date", today),
        "question": meta.get("research_question", ""),
        "lang": lang,
        "mode": meta.get("mode", "fulltext"),
        "source_note": clean_source_note(meta.get("source_note", "")),
        "papers": papers,
        "appendices": appendices,
        "steps": steps,
        "missing": missing,
    }


def normalize(blocks: list[Block]) -> list[Block]:
    """拿掉步驟檔自己的 H1（報告會統一加），其餘標題整理成從 2 級開始。"""
    if blocks and blocks[0].kind == "heading" and blocks[0].level == 1:
        blocks = blocks[1:]
    levels = [b.level for b in blocks if b.kind == "heading"]
    if levels:
        shift = 2 - min(levels)
        for b in blocks:
            if b.kind == "heading":
                b.level = max(2, min(4, b.level + shift))
    return blocks


def strip_h1(md: str) -> str:
    return re.sub(r"\A\s*#\s+[^\n]*\n+", "", md.strip())


def clean_source_note(note: str) -> str:
    """Drop a leading 「來源說明：」 label; the renderer adds its own."""
    return re.sub(r"\A\s*來源說明\s*[：:]\s*", "", note or "").strip()


def disclosure_md(meta: dict, papers: list, steps: list, today: str) -> str:
    done = [str(s["n"]) for s in steps if s["done"]]
    tool = meta.get("ai_tool") or "Claude Code + lit-review-9step plugin"
    model = meta.get("ai_model") or "（未填寫，請在 report.meta.json 的 ai_model 補上）"
    mode = "書目模式（只根據摘要與書目資料）" if meta.get("mode") == "metadata" else "全文模式（分析使用者提供的全文檔案）"
    return "\n".join([
        f"- **工具**：{tool}",
        f"- **模型**：{model}",
        f"- **日期**：{meta.get('date') or today}",
        f"- **分析範圍**：{len(papers)} 篇使用者提供的文獻；{mode}",
        *([f"- **來源說明**：{clean_source_note(meta['source_note'])}"] if meta.get("source_note") else []),
        f"- **AI 參與的步驟**：步驟 {'、'.join(done) if done else '（無）'}，包含論文卡片擷取與各步驟初稿",
        "- **提示詞**：lit-review-9step 的 `references/01`–`09`，改寫自數位時代〈Claude變身「史丹佛博士生」助理〉一文介紹的九個提示（原作者 Jainam Parmar）",
        "- **人工責任**：AI 產出的是初稿。作者需依「人工檢核清單」核對，並對最終內容負責。",
        "- **已知限制**：AI 可能漏擷資料、誤判數值，或把結論講得比原文更廣；引用任何一句前請回原文確認頁碼與上下文。",
        "- **揭露依據**：Flemyng et al. (2025), Cochrane、Campbell、JBI、CEE 對證據綜合使用 AI 的聯合立場聲明。",
    ])


def step_title(s: dict) -> str:
    return f"步驟 {s['n']}｜{s['zh']}（{s['en']}）"


def mode_note(doc: dict) -> str:
    notes = []
    if doc["mode"] == "metadata":
        notes.append("注意：本報告在「書目模式」下產生，只根據摘要與書目資料，沒有讀過全文。"
                     "結論僅供探索，引用前請回原文確認。")
    if doc.get("source_note"):
        notes.append("來源說明：" + doc["source_note"])
    return " ".join(notes)


def corpus_line(doc: dict) -> str:
    n = len(doc["papers"])
    return f"分析文獻：{n} 篇。文中 [P03, p.5] 表示 P03 第 5 頁，[P03, §Results] 表示 P03 的 Results 一節；代號對照見附錄。" if n else ""


# ───────────────────────── Markdown ─────────────────────────

def render_md(doc: dict) -> str:
    f = THEME["fonts"]
    # 前置資料：pandoc 轉 PDF/DOCX 時會用這裡的字型；一般 Markdown 檢視器會忽略
    out = ["---", f"lang: {doc['lang']}", f"mainfont: {f['body']}", f"CJKmainfont: {f['body']}",
           f"monofont: {f['mono']}", f"theme: {THEME['name']}", "---", "",
           f"# {doc['title']}", ""]
    if doc["subtitle"]:
        out += [f"*{doc['subtitle']}*", ""]
    info = [x for x in [doc["author"], doc["date"]] if x]
    if info:
        out += [" · ".join(info), ""]
    if doc["question"]:
        out += [f"**研究問題**：{doc['question']}", ""]
    for line in [corpus_line(doc), mode_note(doc)]:
        if line:
            out += [f"> {line}", ""]
    out += ["## 目錄", ""]
    for s in doc["steps"]:
        anchor = f"step-{s['n']}"
        out.append(f"{s['n']}. [{s['zh']}（{s['en']}）](#{anchor})" + ("" if s["done"] else "（尚未完成）"))
    for a in doc["appendices"]:
        out.append(f"- [{a['title']}](#{a['id']})")
    out.append("")
    for s in doc["steps"]:
        out += [f'<a id="step-{s["n"]}"></a>', "", f"## {step_title(s)}", "", f"*{s['purpose']}*", ""]
        if s["done"]:
            body = s["md"].strip()
            # 拿掉原本的 H1、把標題降一級，讓整份報告的層級一致
            body = re.sub(r"\A#\s+[^\n]*\n+", "", body)
            body = re.sub(r"(?m)^(#{2,5})(\s)", lambda m: "#" + m.group(1) + m.group(2), body)
            out += [body, ""]
        else:
            out += ["> 此步驟尚未完成。", ""]
    for a in doc["appendices"]:
        body = re.sub(r"(?m)^(#{1,4})(\s)", lambda m: "##" + m.group(1) + m.group(2), a["md"])
        out += [f'<a id="{a["id"]}"></a>', "", f"## {a['title']}", "", body, ""]
    return "\n".join(out).rstrip() + "\n"


# ───────────────────────── HTML ─────────────────────────

def build_css() -> str:
    c = {k: "#" + v for k, v in THEME["colors"].items()}
    serif = css_font_stack(THEME, "body")
    mono = ",".join([f'"{THEME["fonts"]["mono"]}"'] + list(THEME["fonts"].get("mono_fallback", [])))
    return f"""
:root{{--bg:{c['background']};--surface:{c['surface']};--line:{c['line']};--ink:{c['text']};--ink2:{c['text_secondary']};
--muted:{c['muted']};--subtle:{c['subtle']};--accent:{c['accent']};--accent-text:{c['accent_text']};--accent-soft:{c['accent_soft']};
--warn:{c['warn']};--warn-soft:{c['warn_soft']};--serif:{serif};--mono:{mono}}}
*{{box-sizing:border-box}}
html{{background:var(--bg)}}
body{{margin:0;font-family:var(--serif);color:var(--ink);background:var(--bg);line-height:1.85;font-size:17px;
-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility}}
.layout{{display:grid;grid-template-columns:280px 1fr;max-width:1240px;margin:0 auto}}
nav{{position:sticky;top:0;align-self:start;height:100vh;overflow:auto;padding:48px 24px 32px 28px;border-right:1px solid var(--line);font-size:14.5px;line-height:1.7}}
nav h2{{font-size:12px;letter-spacing:.14em;color:var(--subtle);font-weight:600;margin:0 0 14px}}
nav ol,nav ul{{padding-left:0;list-style:none;margin:0 0 18px}}nav li{{margin:6px 0}}
nav ol{{counter-reset:s}}nav ol li{{counter-increment:s}}nav ol li::before{{content:counter(s,decimal-leading-zero);color:var(--accent);font-size:12px;margin-right:10px;font-variant-numeric:tabular-nums}}
nav a{{color:var(--ink2);text-decoration:none}}nav a:hover{{color:var(--accent-text)}}
main{{padding:72px 72px 96px;max-width:860px}}
header.cover{{padding-bottom:28px;margin-bottom:36px;border-bottom:1px solid var(--line)}}
header.cover::before{{content:"";display:block;width:56px;height:4px;background:var(--accent);border-radius:2px;margin-bottom:28px}}
header.cover h1{{font-size:38px;line-height:1.3;font-weight:600;margin:0 0 12px;letter-spacing:.01em}}
.subtitle{{color:var(--muted);margin:0;font-size:19px}}.meta{{color:var(--subtle);font-size:14.5px;margin-top:14px}}
.note{{background:var(--surface);border-radius:10px;padding:14px 18px;margin:14px 0;font-size:15px;color:var(--ink2)}}
.note.warn{{background:var(--warn-soft);color:var(--warn)}}
section.step{{margin:80px 0 0;padding-top:8px}}
.step-badge{{display:inline-block;color:var(--accent-text);font-size:13px;letter-spacing:.12em;font-weight:600;margin-bottom:10px}}
.step-badge::before{{content:"";display:inline-block;width:22px;height:2px;background:var(--accent);vertical-align:middle;margin-right:10px}}
section.step>h2{{font-size:30px;line-height:1.35;font-weight:600;margin:0 0 8px}}
section.step>h2 small{{font-size:17px;font-weight:400;color:var(--subtle);margin-left:6px}}
.purpose{{color:var(--muted);margin:0 0 26px;font-size:16.5px}}
h3{{font-size:21px;font-weight:600;margin:40px 0 12px}}h4{{font-size:17.5px;font-weight:600;margin:28px 0 8px}}h5,h6{{font-size:16px}}
p{{margin:0 0 16px}}ul,ol{{padding-left:24px}}li{{margin:4px 0}}li::marker{{color:var(--accent)}}
a{{color:var(--accent-text);text-decoration-color:var(--accent);text-underline-offset:3px}}
strong{{font-weight:700}}
table{{border-collapse:collapse;width:100%;margin:22px 0;font-size:14.5px;line-height:1.6}}
th,td{{border-bottom:1px solid var(--line);padding:9px 12px;vertical-align:top;text-align:left}}
th{{background:var(--surface);font-weight:600;border-bottom:2px solid var(--line)}}
blockquote{{margin:20px 0;padding:4px 0 4px 20px;border-left:3px solid var(--accent);color:var(--ink2);font-style:italic}}
code{{font-family:var(--mono);background:var(--surface);padding:1px 6px;border-radius:4px;font-size:.88em}}
pre{{font-family:var(--mono);background:var(--surface);padding:16px;overflow:auto;border-radius:10px;font-size:14px}}
hr{{border:0;border-top:1px solid var(--line);margin:36px 0}}
.cite{{color:var(--accent-text);font-size:.86em;white-space:nowrap}}.pending{{color:var(--warn)}}
@media (max-width:900px){{.layout{{display:block}}nav{{position:static;height:auto;border-right:0;border-bottom:1px solid var(--line);padding:24px 20px}}main{{padding:40px 22px 64px}}header.cover h1{{font-size:30px}}}}
@media print{{html,body{{background:#fff}}nav{{display:none}}.layout{{display:block}}main{{max-width:none;padding:0}}section.step{{page-break-before:always;margin-top:0}}}}
"""


def blocks_html(blocks: list[Block]) -> str:
    out = []
    for b in blocks:
        if b.kind == "heading":
            lvl = min(6, b.level + 1)  # 步驟標題是 h2，內文從 h3 開始
            out.append(f"<h{lvl}>{inline_html(b.text)}</h{lvl}>")
        elif b.kind == "para":
            out.append(f"<p>{inline_html(b.text)}</p>")
        elif b.kind == "quote":
            out.append(f"<blockquote>{inline_html(b.text)}</blockquote>")
        elif b.kind == "code":
            out.append(f"<pre><code>{html.escape(b.text)}</code></pre>")
        elif b.kind == "hr":
            out.append("<hr>")
        elif b.kind == "table":
            head, *rows = b.rows
            t = ["<table><thead><tr>"] + [f"<th>{inline_html(c)}</th>" for c in head] + ["</tr></thead><tbody>"]
            for r in rows:
                t.append("<tr>" + "".join(f"<td>{inline_html(c)}</td>" for c in r) + "</tr>")
            t.append("</tbody></table>")
            out.append("".join(t))
        elif b.kind == "list":
            out.append(list_html(b))
    return "\n".join(out)


def list_html(b: Block) -> str:
    """產生正確巢狀的清單：子清單放在上一個 <li> 裡面。"""
    tag = "ol" if b.ordered else "ul"
    parts = [f"<{tag}>"]
    depth = 0
    open_li = False
    for d, text in b.items:
        d = min(d, depth + 1)
        if d > depth:
            parts.append("<ul>")
            depth = d
        else:
            if open_li:
                parts.append("</li>")
            while d < depth:
                parts.append("</ul></li>")
                depth -= 1
        parts.append(f"<li>{inline_html(text)}")
        open_li = True
    if open_li:
        parts.append("</li>")
    while depth > 0:
        parts.append("</ul></li>")
        depth -= 1
    parts.append(f"</{tag}>")
    return "".join(parts)


def render_html(doc: dict) -> str:
    e = html.escape
    nav = ["<nav><h2>目錄</h2><ol>"]
    for s in doc["steps"]:
        flag = "" if s["done"] else ' <span class="pending">（未完成）</span>'
        nav.append(f'<li><a href="#step-{s["n"]}">{e(s["zh"])}</a>{flag}</li>')
    nav.append("</ol><ul>" + "".join(f'<li><a href="#{a["id"]}">{e(a["title"])}</a></li>' for a in doc["appendices"]) + "</ul></nav>")
    body = ['<header class="cover">', f"<h1>{e(doc['title'])}</h1>"]
    if doc["subtitle"]:
        body.append(f'<p class="subtitle">{e(doc["subtitle"])}</p>')
    info = " · ".join(x for x in [doc["author"], doc["date"]] if x)
    if info:
        body.append(f'<p class="meta">{e(info)}</p>')
    body.append("</header>")
    if doc["question"]:
        body.append(f'<p><strong>研究問題</strong>：{e(doc["question"])}</p>')
    if corpus_line(doc):
        body.append(f'<div class="note">{e(corpus_line(doc))}</div>')
    if mode_note(doc):
        body.append(f'<div class="note warn">{e(mode_note(doc))}</div>')
    for s in doc["steps"]:
        body.append(f'<section class="step" id="step-{s["n"]}">')
        body.append(f'<span class="step-badge">步驟 {s["n"]} · {e(s["section"])}</span>')
        body.append(f"<h2>{e(s['zh'])}<small>（{e(s['en'])}）</small></h2>")
        body.append(f'<p class="purpose">{e(s["purpose"])}</p>')
        body.append(blocks_html(s["blocks"]))
        body.append("</section>")
    for a in doc["appendices"]:
        body.append(f'<section class="step" id="{a["id"]}"><h2>{e(a["title"])}</h2>')
        body.append(blocks_html(a["blocks"]))
        body.append("</section>")
    lang = "zh-Hant" if doc["lang"].startswith("zh") else doc["lang"]
    return (f'<!DOCTYPE html>\n<html lang="{e(lang)}"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<meta name="theme-color" content="#{THEME["colors"]["background"]}">'
            f'<link rel="preconnect" href="https://fonts.googleapis.com">'
            f'<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
            f'<link rel="stylesheet" href="{e(THEME["fonts"]["web_css"])}">'
            f"<title>{e(doc['title'])}</title><style>{build_css()}</style></head><body>"
            f'<div class="layout">{"".join(nav)}<main>{"".join(body)}</main></div></body></html>\n')


# ───────────────────────── DOCX ─────────────────────────

def render_docx(doc: dict, path: Path) -> None:
    import docx  # type: ignore
    from docx.enum.text import WD_ALIGN_PARAGRAPH  # type: ignore
    from docx.oxml import OxmlElement  # type: ignore
    from docx.oxml.ns import qn  # type: ignore
    from docx.shared import Emu, Pt, RGBColor  # type: ignore

    d = docx.Document()
    C = {k: RGBColor(*rgb(THEME, k)) for k in THEME["colors"]}
    BODY = font("body")

    def set_font(style_or_run, size=None, name=None, color=None):
        name = name or BODY
        f = style_or_run.font
        f.name = name
        if size:
            f.size = Pt(size)
        if color is not None:
            f.color.rgb = color
        el = style_or_run.element if hasattr(style_or_run, "element") else style_or_run._element
        rpr = el.get_or_add_rPr()
        fonts = rpr.find(qn("w:rFonts"))
        if fonts is None:
            fonts = OxmlElement("w:rFonts")
            rpr.insert(0, fonts)
        # 範本的標題樣式用「佈景主題字型」，會蓋過明確字型，所以先拿掉
        for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
            fonts.attrib.pop(qn(attr), None)
        for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            fonts.set(qn(attr), name)

    def shade(cell, hex_color):
        tcpr = cell._tc.get_or_add_tcPr()
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), hex_color)
        tcpr.append(shd)

    def table_borders(table):
        tblpr = table._tbl.tblPr
        borders = OxmlElement("w:tblBorders")
        for edge in ("top", "bottom", "insideH"):
            el = OxmlElement(f"w:{edge}")
            el.set(qn("w:val"), "single")
            el.set(qn("w:sz"), "6")
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), THEME["colors"]["line"])
            borders.append(el)
        for edge in ("left", "right", "insideV"):
            el = OxmlElement(f"w:{edge}")
            el.set(qn("w:val"), "nil")
            borders.append(el)
        tblpr.append(borders)

    sz = THEME["sizes"]
    normal = d.styles["Normal"]
    set_font(normal, sz.get("docx_body_pt", 11), color=C["text"])
    normal.paragraph_format.line_spacing = sz.get("docx_line_spacing", 1.4)
    normal.paragraph_format.space_after = Pt(6)
    heading_sizes = {"Title": 28, "Subtitle": 14, "Heading 1": 20, "Heading 2": 15, "Heading 3": 13, "Heading 4": 12}
    heading_colors = {"Title": C["text"], "Subtitle": C["muted"], "Heading 1": C["text"],
                      "Heading 2": C["text"], "Heading 3": C["text_secondary"], "Heading 4": C["text_secondary"]}
    for name, size in heading_sizes.items():
        st = d.styles[name]
        set_font(st, size, color=heading_colors[name])
        st.font.italic = False
        st.font.bold = name not in ("Subtitle",)
        st.paragraph_format.space_before = Pt(18 if name.startswith("Heading") else 0)
        st.paragraph_format.space_after = Pt(8)
    # 標題底線換成陶土色細線
    title_ppr = d.styles["Title"].element.get_or_add_pPr()
    for old in title_ppr.findall(qn("w:pBdr")):
        title_ppr.remove(old)
    pbdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    for k, v in (("w:val", "single"), ("w:sz", "12"), ("w:space", "8"), ("w:color", THEME["colors"]["accent"])):
        bottom.set(qn(k), v)
    pbdr.append(bottom)
    title_ppr.append(pbdr)
    quote = d.styles["Quote"]
    set_font(quote, color=C["text_secondary"])
    quote.font.italic = True
    for name in ("List Bullet", "List Bullet 2", "List Bullet 3", "List Number"):
        set_font(d.styles[name])
    # 米白頁面底色（Word 畫面上顯示；列印時 Word 預設不印底色）
    bg = OxmlElement("w:background")
    bg.set(qn("w:color"), THEME["colors"]["background"])
    d.element.insert(0, bg)
    disp = OxmlElement("w:displayBackgroundShape")
    d.settings.element.append(disp)

    def add_runs(par, text):
        for style, t, url in inline_runs(text):
            r = par.add_run(t)
            set_font(r)
            if style == "b":
                r.bold = True
            elif style == "i":
                r.italic = True
            elif style == "c":
                set_font(r, name=font("mono"))
            elif style == "a":
                r.underline = True
                r.font.color.rgb = C["accent_text"]
            if re.fullmatch(r"\[P\d{2}[^\]]*\]", t.strip()):
                r.font.color.rgb = C["accent_text"]

    sec0 = d.sections[0]
    usable_width = int(sec0.page_width - sec0.left_margin - sec0.right_margin)

    def add_blocks(blocks):
        for b in blocks:
            if b.kind == "heading":
                add_runs(d.add_heading("", level=min(4, b.level)), b.text)
            elif b.kind == "para":
                add_runs(d.add_paragraph(), b.text)
            elif b.kind == "quote":
                add_runs(d.add_paragraph(style="Quote"), b.text)
            elif b.kind == "code":
                p = d.add_paragraph()
                r = p.add_run(b.text)
                set_font(r, 9, name=font("mono"))
            elif b.kind == "hr":
                d.add_paragraph("")
            elif b.kind == "list":
                for depth, text in b.items:
                    base = "List Number" if (b.ordered and depth == 0) else "List Bullet"
                    style = base if depth == 0 else f"{base} {depth + 1}"
                    add_runs(d.add_paragraph(style=style), text)
            elif b.kind == "table":
                rows = b.rows
                t = d.add_table(rows=len(rows), cols=len(rows[0]))
                table_borders(t)
                widths = column_widths(rows, usable_width)
                t.autofit = False
                for ci, w in enumerate(widths):
                    t.columns[ci].width = Emu(w)
                for ri, row in enumerate(rows):
                    for ci, cell in enumerate(row):
                        c = t.cell(ri, ci)
                        c.width = Emu(widths[ci])
                        c.text = ""
                        if ri == 0:
                            shade(c, THEME["colors"]["surface"])
                        add_runs(c.paragraphs[0], cell)
                        c.paragraphs[0].paragraph_format.line_spacing = 1.2
                        for r in c.paragraphs[0].runs:
                            r.font.size = Pt(9.5)
                            if ri == 0:
                                r.bold = True
                d.add_paragraph("")

    # 封面
    t = d.add_paragraph(style="Title")
    add_runs(t, doc["title"])
    if doc["subtitle"]:
        add_runs(d.add_paragraph(style="Subtitle"), doc["subtitle"])
    info = " · ".join(x for x in [doc["author"], doc["date"]] if x)
    if info:
        set_font(d.add_paragraph().add_run(info), color=C["subtle"])
    if doc["question"]:
        add_runs(d.add_paragraph(), f"**研究問題**：{doc['question']}")
    for line in [corpus_line(doc), mode_note(doc)]:
        if line:
            add_runs(d.add_paragraph(style="Quote"), line)

    # 目錄（Word 開啟後按 F9 或「更新功能變數」即可產生）
    d.add_heading("目錄", level=1)
    p = d.add_paragraph()
    run = p.add_run()
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-2" \\h \\z \\u'
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    placeholder = OxmlElement("w:t")
    placeholder.text = "（在 Word 中按右鍵 →「更新功能變數」即可顯示目錄）"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    for el in (fld_begin, instr, fld_sep, placeholder, fld_end):
        run._r.append(el)
    for s in doc["steps"]:
        p = d.add_paragraph(f"{s['n']}. {s['zh']}（{s['en']}）" + ("" if s["done"] else "（尚未完成）"))
        p.paragraph_format.space_after = Pt(0)
    for a in doc["appendices"]:
        p = d.add_paragraph(a["title"])
        p.paragraph_format.space_after = Pt(0)

    for s in doc["steps"]:
        d.add_page_break()
        add_runs(d.add_heading("", level=1), step_title(s))
        pp = d.add_paragraph()
        r = pp.add_run(s["purpose"])
        r.italic = True
        set_font(r, color=C["muted"])
        add_blocks(s["blocks"])

    for a in doc["appendices"]:
        d.add_page_break()
        d.add_heading(a["title"], level=1)
        add_blocks(a["blocks"])

    d.core_properties.title = doc["title"]
    if doc["author"]:
        d.core_properties.author = doc["author"]
    for sec in d.sections:
        fp = sec.footer.paragraphs[0]
        fp.text = ""
        set_font(fp.add_run(doc["title"]), 9, color=C["subtle"])
        fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    d.save(str(path))


# ───────────────────────── PPTX ─────────────────────────

def column_widths(rows: list[list[str]], total: int) -> list[int]:
    """依每欄內容長度分配欄寬：短欄（代號、分數）窄、長欄（主張、限制）寬。"""
    ncols = len(rows[0])
    need = []
    for ci in range(ncols):
        lengths = [text_units(plain(r[ci])) for r in rows if ci < len(r)]
        longest = max(lengths) if lengths else 1
        avg = sum(lengths) / max(len(lengths), 1)
        # 標題列至少要放得下；長文字欄以平均長度為主，避免一格長文把整欄撐爆
        head = text_units(plain(rows[0][ci])) if ci < len(rows[0]) else 1
        need.append(max(head, min(longest, 8), min(avg * 1.3, 60)))
    raw = [max(n, 4) for n in need]
    s = sum(raw)
    widths = [int(total * r / s) for r in raw]
    # 每欄至少 0.45 吋，多的從最寬欄扣
    floor = 411480
    for i, w in enumerate(widths):
        if w < floor:
            widths[widths.index(max(widths))] -= floor - w
            widths[i] = floor
    # 整數捨去的餘數補給最寬欄，總寬剛好等於 total
    widths[widths.index(max(widths))] += total - sum(widths)
    return widths


def text_units(s: str) -> int:
    return sum(2 if ord(ch) > 0x2E80 else 1 for ch in s)


def clip(s: str, limit: int) -> str:
    if text_units(s) <= limit:
        return s
    out, n = [], 0
    for ch in s:
        n += 2 if ord(ch) > 0x2E80 else 1
        if n > limit - 2:
            break
        out.append(ch)
    return "".join(out).rstrip() + "…"


def split_sentences(s: str) -> list[str]:
    parts = re.findall(r"[^。！？!?]+[。！？!?]?(?:[」』）)]*)", s)
    out = [p.strip() for p in parts if p.strip()]
    return out or [s]


def build_slide_units(blocks: list[Block]) -> list[dict]:
    """依 2–3 級標題把步驟切成投影片單位：{title, lines:[(depth,text,style)], tables:[rows], notes:[]}。"""
    units, cur = [], {"title": "", "lines": [], "tables": [], "notes": []}

    def push():
        if cur["lines"] or cur["tables"]:
            units.append(dict(cur))

    for b in blocks:
        if b.kind == "heading" and b.level <= 3:
            push()
            cur = {"title": plain(b.text), "lines": [], "tables": [], "notes": []}
        elif b.kind == "heading":
            cur["lines"].append((0, plain(b.text), "b"))
        elif b.kind == "para":
            txt = plain(b.text)
            cur["notes"].append(txt)
            if text_units(txt) > 170:
                # 長段落拆成句子，各成一行；太多句時只放前四句，完整內容在備忘稿
                sents = split_sentences(txt)
                for sent in sents[:4]:
                    cur["lines"].append((0, sent, ""))
                if len(sents) > 4:
                    cur["lines"].append((1, "（其餘內容見備忘稿）", "i"))
            else:
                cur["lines"].append((0, txt, ""))
        elif b.kind == "quote":
            txt = plain(b.text)
            cur["notes"].append(txt)
            cur["lines"].append((0, txt, "i"))
        elif b.kind == "list":
            for depth, text in b.items:
                txt = plain(text)
                cur["notes"].append(("  " * depth) + "• " + txt)
                cur["lines"].append((depth, txt, ""))
        elif b.kind == "table":
            cur["tables"].append(b.rows)
            cur["notes"].append("\n".join(" | ".join(plain(c) for c in r) for r in b.rows))
    push()
    return units


def render_pptx(doc: dict, path: Path) -> None:
    from pptx import Presentation  # type: ignore
    from pptx.dml.color import RGBColor  # type: ignore
    from pptx.enum.shapes import MSO_SHAPE  # type: ignore
    from pptx.enum.text import PP_ALIGN  # type: ignore
    from pptx.oxml.ns import qn  # type: ignore
    from pptx.util import Emu, Inches, Pt  # type: ignore

    C = {k: RGBColor(*rgb(THEME, k)) for k in THEME["colors"]}
    ACCENT, MUTED, INK = C["accent_text"], C["muted"], C["text"]
    BODY = font("body")
    prs = Presentation()
    prs.slide_width, prs.slide_height = Inches(13.333), Inches(7.5)
    L_TITLE, L_CONTENT, L_SECTION, L_TONLY = (prs.slide_layouts[i] for i in (0, 1, 2, 5))
    _add_slide = prs.slides.add_slide

    def add_slide(layout, dark=False):
        """每張投影片都是米白底；章節頁用淺陶土色底。"""
        sl = _add_slide(layout)
        fill = sl.background.fill
        fill.solid()
        fill.fore_color.rgb = C["accent_soft"] if dark else C["background"]
        return sl

    def bar(slide, left, top, width, height, color):
        shp = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, left, top, width, height)
        shp.fill.solid()
        shp.fill.fore_color.rgb = color
        shp.line.fill.background()
        shp.shadow.inherit = False
        return shp

    def style_run(run, size=None, bold=None, italic=None, color=None):
        f = run.font
        f.name = BODY
        if color is None:
            color = INK
        if size:
            f.size = Pt(size)
        if bold is not None:
            f.bold = bold
        if italic is not None:
            f.italic = italic
        if color is not None:
            f.color.rgb = color
        rpr = run._r.get_or_add_rPr()
        for tag in ("a:ea", "a:cs"):
            el = rpr.find(qn(tag))
            if el is None:
                el = rpr.makeelement(qn(tag), {})
                rpr.append(el)
            el.set("typeface", BODY)

    def set_text(shape, text, size, bold=False, color=None):
        tf = shape.text_frame
        tf.clear()
        tf.word_wrap = True
        for i, line in enumerate(text.split("\n")):
            para = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
            para.alignment = PP_ALIGN.LEFT
            r = para.add_run()
            r.text = line
            style_run(r, size, bold, color=color)

    def place_title(slide, text, size=28):
        t = slide.shapes.title
        t.left, t.top, t.width, t.height = Inches(0.6), Inches(0.42), Inches(12.1), Inches(0.9)
        set_text(t, clip(text, 90), size, True, INK)
        bar(slide, Inches(0.6), Inches(0.32), Inches(0.7), Inches(0.06), C["accent"])
        return t

    def footer(slide, text):
        bar(slide, Inches(0.6), Inches(6.95), Inches(12.1), Emu(9525), C["line"])
        tb = slide.shapes.add_textbox(Inches(0.6), Inches(7.0), Inches(12.1), Inches(0.35))
        set_text(tb, text, 11, color=C["subtle"])

    def add_notes(slide, notes):
        if notes:
            slide.notes_slide.notes_text_frame.text = "\n".join(notes)[:20000]

    # 封面
    s = add_slide(L_TITLE)
    bar(s, Inches(0.9), Inches(2.05), Inches(1.0), Inches(0.08), C["accent"])
    s.shapes.title.left, s.shapes.title.top = Inches(0.9), Inches(2.3)
    s.shapes.title.width, s.shapes.title.height = Inches(11.5), Inches(2.0)
    s.placeholders[1].left, s.placeholders[1].top = Inches(0.9), Inches(4.45)
    s.placeholders[1].width, s.placeholders[1].height = Inches(11.5), Inches(1.4)
    set_text(s.shapes.title, doc["title"], 40, True, INK)
    sub = "\n".join(x for x in [doc["subtitle"], " · ".join(y for y in [doc["author"], doc["date"]] if y)] if x)
    set_text(s.placeholders[1], sub, 20, color=MUTED)
    add_notes(s, [x for x in [doc["question"], corpus_line(doc), mode_note(doc)] if x])

    # 議程
    s = add_slide(L_CONTENT)
    place_title(s, "九個步驟")
    body = s.placeholders[1]
    body.left, body.top, body.width, body.height = Inches(0.8), Inches(1.4), Inches(11.8), Inches(5.4)
    tf = body.text_frame
    tf.clear()
    for i, st in enumerate(doc["steps"]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run()
        r.text = f"{st['n']}. {st['zh']}（{st['en']}）— {st['purpose']}"
        style_run(r, 17)
    footer(s, corpus_line(doc) or doc["title"])

    MAX_LINES = 10
    for st in doc["steps"]:
        sec = add_slide(L_SECTION, dark=True)
        num = sec.shapes.add_textbox(Inches(0.9), Inches(1.2), Inches(4), Inches(1.6))
        set_text(num, f"{st['n']:02d}", 72, True, C["accent"])
        sec.shapes.title.left, sec.shapes.title.top = Inches(0.9), Inches(3.0)
        sec.shapes.title.width, sec.shapes.title.height = Inches(11.5), Inches(1.3)
        sec.placeholders[1].left, sec.placeholders[1].top = Inches(0.9), Inches(4.4)
        sec.placeholders[1].width, sec.placeholders[1].height = Inches(11.5), Inches(1.4)
        set_text(sec.shapes.title, f"步驟 {st['n']}｜{st['zh']}", 36, True, INK)
        set_text(sec.placeholders[1], f"{st['en']} · {st['purpose']}", 18, color=C["text_secondary"])
        if not st["done"]:
            continue
        for unit in build_slide_units(st["blocks"]):
            title = unit["title"] or st["zh"]
            # 文字投影片（超過行數就分頁）
            pages, page, used = [], [], 0
            for depth, text, sty in unit["lines"]:
                t = clip(text, 180)
                need = max(1, math.ceil(text_units(t) / 96))
                if page and used + need > MAX_LINES:
                    pages.append(page)
                    page, used = [], 0
                page.append((depth, t, sty))
                used += need
            if page:
                pages.append(page)
            for pi, page in enumerate(pages):
                sl = add_slide(L_CONTENT)
                place_title(sl, title + ("（續）" if pi else ""))
                ph = sl.placeholders[1]
                ph.left, ph.top, ph.width, ph.height = Inches(0.8), Inches(1.35), Inches(11.8), Inches(5.5)
                tf = ph.text_frame
                tf.clear()
                tf.word_wrap = True
                for li, (depth, text, sty) in enumerate(page):
                    p = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
                    p.level = depth
                    r = p.add_run()
                    r.text = text
                    style_run(r, 18 if depth == 0 else 16, bold=(sty == "b"), italic=(sty == "i"))
                footer(sl, f"步驟 {st['n']}｜{st['zh']}")
                add_notes(sl, unit["notes"])
            # 表格投影片
            for rows in unit["tables"]:
                head, *data = rows
                chunks = [data[i:i + 7] for i in range(0, max(len(data), 1), 7)] or [[]]
                for ci, chunk in enumerate(chunks):
                    sl = add_slide(L_TONLY)
                    place_title(sl, title + ("（表，續）" if ci else "（表）"))
                    nrows, ncols = len(chunk) + 1, len(head)
                    height = Inches(min(5.4, 0.55 * nrows))
                    gt = sl.shapes.add_table(nrows, ncols, Inches(0.6), Inches(1.4), Inches(12.1), height).table
                    for c, w in enumerate(column_widths([head] + chunk, int(Inches(12.1)))):
                        gt.columns[c].width = Emu(w)
                    limit = max(30, int(260 / ncols))
                    for r_i, row in enumerate([head] + chunk):
                        for c_i, cell in enumerate(row):
                            cell_obj = gt.cell(r_i, c_i)
                            cell_obj.fill.solid()
                            cell_obj.fill.fore_color.rgb = C["surface"] if r_i == 0 else C["background"]
                            tfc = cell_obj.text_frame
                            tfc.clear()
                            tfc.word_wrap = True
                            run = tfc.paragraphs[0].add_run()
                            run.text = clip(plain(cell), limit)
                            style_run(run, 12 if r_i else 13, bold=(r_i == 0))
                    footer(sl, f"步驟 {st['n']}｜{st['zh']}")
                    add_notes(sl, ["\n".join(" | ".join(plain(c) for c in r) for r in [head] + chunk)])

    # 附錄：人工檢核清單與 AI 使用揭露（文字投影片），最後是文獻清單
    for a in doc["appendices"]:
        if a["title"].endswith("文獻清單"):
            continue
        lines = []
        for b in a["blocks"]:
            if b.kind == "list":
                lines += [plain(t) for _, t in b.items]
            elif b.kind in ("para", "quote"):
                lines.append(plain(b.text))
        for pi in range(0, max(len(lines), 1), 8):
            sl = add_slide(L_CONTENT)
            place_title(sl, a["title"] + ("（續）" if pi else ""))
            ph = sl.placeholders[1]
            ph.left, ph.top, ph.width, ph.height = Inches(0.8), Inches(1.35), Inches(11.8), Inches(5.5)
            tf = ph.text_frame
            tf.clear()
            tf.word_wrap = True
            for li, line in enumerate(lines[pi:pi + 8] or ["（無）"]):
                p = tf.paragraphs[0] if li == 0 else tf.add_paragraph()
                r = p.add_run()
                r.text = clip(line, 170)
                style_run(r, 15)
            add_notes(sl, [a["md"]])

    # 收尾：文獻數量
    s = add_slide(L_CONTENT)
    place_title(s, "附錄：分析文獻")
    ph = s.placeholders[1]
    ph.left, ph.top, ph.width, ph.height = Inches(0.8), Inches(1.35), Inches(11.8), Inches(5.5)
    tf = ph.text_frame
    tf.clear()
    ref_app = next((a for a in doc["appendices"] if a["title"].endswith("文獻清單")), None)
    items = []
    if ref_app:
        for b in ref_app["blocks"]:
            if b.kind == "list":
                items += [plain(t) for d, t in b.items if d == 0]
            elif b.kind == "para":
                items.append(plain(b.text))
            elif b.kind == "table":
                items += [" ".join(plain(c) for c in r[:3]) for r in b.rows[1:]]
    if not items:
        items = [f"{p['id']}　{p.get('title_guess') or p['file']}" for p in doc["papers"]]
    total = len(items)
    items = items[:10]
    if total > 10:
        items.append(f"…共 {total} 篇，完整清單見報告附錄")
    s.shapes.title.text_frame.text = ""
    place_title(s, ref_app["title"] if ref_app else "附錄：分析文獻")
    add_notes(s, [ref_app["md"]] if ref_app else [])
    for i, it in enumerate(items or ["（沒有文獻清單）"]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        r = p.add_run()
        r.text = clip(it, 170)
        style_run(r, 13)
    prs.save(str(path))


# ───────────────────────── main ─────────────────────────

def slugify(s: str) -> str:
    # 拿掉全形與半形標點，空白換成 -，避免在 Windows／雲端硬碟上出問題
    s = re.sub(r"[\\/:*?\"<>|？：，。、；！「」『』（）()【】《》〈〉\[\]\s]+", "-", s).strip("-")
    return s[:50] or "literature-report"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("workspace")
    ap.add_argument("--format", default="md", help="md, html, docx, pptx, all，或用逗號列出多種")
    ap.add_argument("--out-dir", help="輸出資料夾（預設 <workspace>/exports）")
    ap.add_argument("--name", help="檔名（不含副檔名，預設用報告標題）")
    ap.add_argument("--strict", action="store_true", help="缺任何步驟就不輸出")
    ap.add_argument("--theme", help="外觀設定 JSON（預設 lit-review-export/theme/theme.json）")
    args = ap.parse_args()
    if args.theme:
        global THEME
        THEME = load_theme(args.theme)

    ws = Path(args.workspace).expanduser().resolve()
    if not (ws / "steps").is_dir():
        print(f"{ws} 裡沒有 steps/ 資料夾，請確認這是 _litreview 工作區。", file=sys.stderr)
        return 2
    fmts = FORMATS if args.format == "all" else [f.strip().lower() for f in args.format.split(",")]
    fmts = ["md" if f in ("markdown",) else f for f in fmts]
    bad = [f for f in fmts if f not in FORMATS]
    if bad:
        print(f"不支援的格式：{bad}；可用 {FORMATS} 或 all", file=sys.stderr)
        return 2

    doc = load_workspace(ws, args.strict)
    out_dir = Path(args.out_dir).expanduser().resolve() if args.out_dir else ws / "exports"
    out_dir.mkdir(parents=True, exist_ok=True)
    name = args.name or slugify(doc["title"])

    written = []
    for f in fmts:
        path = out_dir / f"{name}.{f}"
        if f == "md":
            path.write_text(render_md(doc), encoding="utf-8")
        elif f == "html":
            path.write_text(render_html(doc), encoding="utf-8")
        elif f == "docx":
            render_docx(doc, path)
        elif f == "pptx":
            render_pptx(doc, path)
        written.append(path)
    for p in written:
        print(f"OK {p}  ({p.stat().st_size:,} bytes)")
    if doc["missing"]:
        print(f"注意：步驟 {doc['missing']} 尚未完成，報告中已標記。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
