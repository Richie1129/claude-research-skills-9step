"""極簡 Markdown 解析器：把九步驟的 Markdown 轉成區塊，讓 HTML / DOCX / PPTX 共用同一份結構。

支援：# 標題（1–4 級）、段落、無序／有序清單（三層縮排，- [ ] 核取方塊）、> 引言、表格、``` 程式碼區塊、---
行內：**粗體**、*斜體*、`程式碼`、[文字](網址)
不依賴任何第三方套件。
"""
from __future__ import annotations

import html
import re
from dataclasses import dataclass, field

INLINE_RE = re.compile(
    r"(\*\*(?P<b>.+?)\*\*)|(`(?P<c>[^`]+)`)|(\[(?P<lt>[^\]]+)\]\((?P<lu>[^)\s]+)\))|(?<![\w*])\*(?P<i>[^*\s][^*]*?)\*(?!\w)"
)


@dataclass
class Block:
    kind: str  # heading | para | list | quote | table | code | hr
    text: str = ""
    level: int = 0  # heading level
    ordered: bool = False
    items: list = field(default_factory=list)  # list: [(depth, text)]
    rows: list = field(default_factory=list)  # table: [[cell...]...], first row = header


def inline_runs(text: str) -> list[tuple[str, str, str]]:
    """把行內格式切成 (樣式, 文字, 連結) 的序列；樣式為 '', 'b', 'i', 'c', 'a'。"""
    runs = []
    pos = 0
    for m in INLINE_RE.finditer(text):
        if m.start() > pos:
            runs.append(("", text[pos:m.start()], ""))
        if m.group("b") is not None:
            runs.append(("b", m.group("b"), ""))
        elif m.group("c") is not None:
            runs.append(("c", m.group("c"), ""))
        elif m.group("lt") is not None:
            runs.append(("a", m.group("lt"), m.group("lu")))
        else:
            runs.append(("i", m.group("i"), ""))
        pos = m.end()
    if pos < len(text):
        runs.append(("", text[pos:], ""))
    return runs


def checkbox(text: str) -> str:
    """把清單項目開頭的 [ ] / [x] 換成 ☐ / ☑。"""
    return re.sub(r"^\[( |x|X)\]\s*", lambda m: "☐ " if m.group(1) == " " else "☑ ", text)


def plain(text: str) -> str:
    return "".join(r[1] for r in inline_runs(text))


def inline_html(text: str) -> str:
    out = []
    for style, t, url in inline_runs(text):
        t = html.escape(t)
        if style == "b":
            out.append(f"<strong>{t}</strong>")
        elif style == "i":
            out.append(f"<em>{t}</em>")
        elif style == "c":
            out.append(f"<code>{t}</code>")
        elif style == "a":
            safe = url if re.match(r"^(https?://|#|mailto:)", url) else "#"
            out.append(f'<a href="{html.escape(safe)}">{t}</a>')
        else:
            out.append(t)
    # 引用標記 [P03, p.5] 加上樣式
    s = "".join(out)
    return re.sub(r"\[(P\d{2,3}(?:[^\]]{0,40}))\]", r'<span class="cite">[\1]</span>', s)


LIST_RE = re.compile(r"^(?P<indent>\s*)(?P<marker>[-*+]|\d+[.)])\s+(?P<text>.*)$")


def _split_row(line: str) -> list[str]:
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def parse(md: str) -> list[Block]:
    lines = md.replace("\r\n", "\n").split("\n")
    blocks: list[Block] = []
    i = 0
    para: list[str] = []

    def flush_para():
        if para:
            blocks.append(Block("para", text=" ".join(s.strip() for s in para)))
            para.clear()

    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            flush_para()
            i += 1
            continue
        if stripped.startswith("<!--"):
            flush_para()
            while i < len(lines) and "-->" not in lines[i]:
                i += 1
            i += 1
            continue
        if stripped.startswith("```"):
            flush_para()
            code = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                code.append(lines[i])
                i += 1
            blocks.append(Block("code", text="\n".join(code)))
            i += 1
            continue
        m = re.match(r"^(#{1,6})\s+(.*?)\s*#*$", stripped)
        if m:
            flush_para()
            blocks.append(Block("heading", text=m.group(2), level=len(m.group(1))))
            i += 1
            continue
        if re.fullmatch(r"(-{3,}|\*{3,}|_{3,})", stripped):
            flush_para()
            blocks.append(Block("hr"))
            i += 1
            continue
        if stripped.startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?\s*:?-{2,}", lines[i + 1]):
            flush_para()
            rows = [_split_row(line)]
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(_split_row(lines[i]))
                i += 1
            width = len(rows[0])
            rows = [(r + [""] * width)[:width] for r in rows]
            blocks.append(Block("table", rows=rows))
            continue
        if stripped.startswith(">"):
            flush_para()
            quote = []
            while i < len(lines) and lines[i].strip().startswith(">"):
                quote.append(lines[i].strip()[1:].strip())
                i += 1
            blocks.append(Block("quote", text=" ".join(q for q in quote if q)))
            continue
        lm = LIST_RE.match(line)
        if lm:
            flush_para()
            ordered = lm.group("marker")[0].isdigit()
            items = []
            base = len(lm.group("indent").replace("\t", "    "))
            while i < len(lines):
                cur = lines[i]
                cm = LIST_RE.match(cur)
                if cm:
                    ind = len(cm.group("indent").replace("\t", "    "))
                    depth = max(0, min(2, (ind - base) // 2))
                    items.append([depth, checkbox(cm.group("text").strip())])
                    i += 1
                elif cur.strip() and cur.startswith((" ", "\t")) and items:
                    items[-1][1] += " " + cur.strip()  # 清單項目的續行
                    i += 1
                else:
                    break
            blocks.append(Block("list", ordered=ordered, items=[tuple(x) for x in items]))
            continue
        para.append(line)
        i += 1
    flush_para()
    return blocks
