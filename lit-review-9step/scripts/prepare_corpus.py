#!/usr/bin/env python3
"""把論文資料夾（或檔案清單）整理成九步驟分析可用的工作區。

用法：
    python3 prepare_corpus.py <papers_folder> [--out DIR]
    python3 prepare_corpus.py --files a.pdf b.docx ... --out DIR

會做的事：
  1. 找出支援的檔案（.pdf .docx .txt .md .html .htm），依檔名排序，給每篇一個代號 P01、P02…
  2. 抽出全文到 <out>/texts/Pxx.txt，PDF 每頁前面加上 [[p.N]] 頁碼標記，方便之後引用頁數。
  3. 寫出 <out>/inventory.json 與 <out>/inventory.md（代號、檔名、頁數、字元數、可能的標題、警告）。
  4. 字數過少的 PDF 會標記為「可能是掃描檔，需要 OCR」。

預設輸出資料夾是 <papers_folder>/_litreview。重跑時，已存在的代號對應會保留，不會打亂。
只用標準函式庫加上 pypdf / pdfplumber / python-docx（有哪個用哪個），也可退回系統的 pdftotext。
"""
from __future__ import annotations

import argparse
import datetime as _dt
import html
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

SUPPORTED = {".pdf", ".docx", ".txt", ".md", ".markdown", ".html", ".htm"}
SKIP_DIRS = {"_litreview", ".git", "__pycache__", "node_modules"}
MIN_CHARS_PER_PAGE = 200  # 低於這個平均值的 PDF 視為可能是掃描檔


def extract_pdf(path: Path) -> tuple[str, int, str]:
    """回傳 (文字, 頁數, 使用的方法)。"""
    errors = []
    try:
        from pypdf import PdfReader  # type: ignore

        reader = PdfReader(str(path))
        pages = []
        for i, page in enumerate(reader.pages, 1):
            try:
                t = page.extract_text() or ""
            except Exception as exc:  # 個別頁面壞掉時不要整篇放棄
                t = f"[第 {i} 頁無法抽取：{exc}]"
            pages.append(f"[[p.{i}]]\n{t.strip()}")
        text = "\n\n".join(pages)
        if text.strip():
            return text, len(reader.pages), "pypdf"
    except Exception as exc:
        errors.append(f"pypdf: {exc}")
    try:
        import pdfplumber  # type: ignore

        with pdfplumber.open(str(path)) as pdf:
            pages = [f"[[p.{i}]]\n{(p.extract_text() or '').strip()}" for i, p in enumerate(pdf.pages, 1)]
            return "\n\n".join(pages), len(pdf.pages), "pdfplumber"
    except Exception as exc:
        errors.append(f"pdfplumber: {exc}")
    if shutil.which("pdftotext"):
        try:
            out = subprocess.run(["pdftotext", "-layout", str(path), "-"], capture_output=True, text=True, timeout=180)
            pages = out.stdout.split("\f")
            pages = [p for p in pages]
            if pages and not pages[-1].strip():
                pages = pages[:-1]
            text = "\n\n".join(f"[[p.{i}]]\n{p.strip()}" for i, p in enumerate(pages, 1))
            return text, len(pages), "pdftotext"
        except Exception as exc:
            errors.append(f"pdftotext: {exc}")
    raise RuntimeError("; ".join(errors) or "沒有可用的 PDF 抽取工具")


def extract_docx(path: Path) -> tuple[str, int, str]:
    import docx  # type: ignore

    d = docx.Document(str(path))
    parts = [p.text for p in d.paragraphs]
    for table in d.tables:
        for row in table.rows:
            parts.append(" | ".join(c.text.strip() for c in row.cells))
    return "\n".join(parts), 0, "python-docx"


def extract_html(path: Path) -> tuple[str, int, str]:
    raw = path.read_text(encoding="utf-8", errors="replace")
    raw = re.sub(r"(?is)<(script|style)[^>]*>.*?</\1>", " ", raw)
    raw = re.sub(r"(?i)<br\s*/?>|</p>|</h\d>|</li>|</div>", "\n", raw)
    text = html.unescape(re.sub(r"<[^>]+>", " ", raw))
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n\s*\n+", "\n\n", text)
    return text.strip(), 0, "html"


def extract(path: Path) -> tuple[str, int, str]:
    ext = path.suffix.lower()
    if ext == ".pdf":
        return extract_pdf(path)
    if ext == ".docx":
        return extract_docx(path)
    if ext in {".html", ".htm"}:
        return extract_html(path)
    return path.read_text(encoding="utf-8", errors="replace"), 0, "text"


def guess_title(text: str) -> str:
    lines = [l.strip() for l in text.splitlines()]
    for i, s in enumerate(lines):
        if not s or s.startswith("[[p."):
            continue
        # Markdown 標題：取 # 後面的文字，並且不和下一行接起來
        md_heading = re.match(r"^#{1,6}\s+(.*)$", s)
        if md_heading:
            if len(md_heading.group(1).strip()) >= 12:
                return md_heading.group(1).strip()[:200]
            continue
        if len(s) < 12 or re.fullmatch(r"[\d\W]+", s):
            continue
        if re.search(r"(?i)^(arxiv|doi|http|journal|vol\.|volume|copyright|received|preprint)", s):
            continue
        # PDF 標題常折成兩行：上一行沒有句尾標點、下一行不像作者或摘要時接起來
        nxt = lines[i + 1] if i + 1 < len(lines) else ""
        if (nxt and not re.search(r"[.。?？]$", s) and len(nxt) < 120
                and not re.search(r"(?i)(abstract|摘要|\band\b.*\.|university|@|\d{4})", nxt)
                and not re.match(r"^[A-Z]\.\s", nxt)):
            s = f"{s} {nxt}"
        return s[:200]
    return ""


def guess_year(text: str) -> str:
    head = text[:4000]
    years = re.findall(r"\b(19[5-9]\d|20[0-4]\d)\b", head)
    return years[0] if years else ""


def discover(folder: Path, out: Path) -> list[Path]:
    files = []
    for p in sorted(folder.rglob("*")):
        if not p.is_file() or p.suffix.lower() not in SUPPORTED:
            continue
        rel_parts = p.relative_to(folder).parts
        if any(part in SKIP_DIRS or part.startswith(".") for part in rel_parts[:-1]):
            continue
        if p.name.startswith((".", "~$")):
            continue
        try:
            p.relative_to(out)
            continue  # 不要把輸出資料夾裡的東西當成論文
        except ValueError:
            pass
        files.append(p)
    return files


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("folder", nargs="?", help="放論文的資料夾")
    ap.add_argument("--files", nargs="+", help="不用資料夾，直接列出檔案")
    ap.add_argument("--out", help="輸出資料夾（預設 <folder>/_litreview）")
    args = ap.parse_args()

    if not args.folder and not args.files:
        ap.error("請給一個資料夾，或用 --files 列出檔案")

    if args.folder:
        folder = Path(args.folder).expanduser().resolve()
        if not folder.is_dir():
            print(f"找不到資料夾：{folder}", file=sys.stderr)
            return 2
        out = Path(args.out).expanduser().resolve() if args.out else folder / "_litreview"
        files = discover(folder, out)
    else:
        files = [Path(f).expanduser().resolve() for f in args.files]
        missing = [str(f) for f in files if not f.is_file()]
        if missing:
            print("找不到這些檔案：" + ", ".join(missing), file=sys.stderr)
            return 2
        out = Path(args.out).expanduser().resolve() if args.out else Path.cwd() / "_litreview"
        folder = None

    if not files:
        print("沒有找到支援的檔案（.pdf .docx .txt .md .html）。", file=sys.stderr)
        return 3

    (out / "texts").mkdir(parents=True, exist_ok=True)
    (out / "cards").mkdir(exist_ok=True)
    (out / "steps").mkdir(exist_ok=True)

    # 保留舊的代號對應，重跑不會打亂 P 代號
    inv_path = out / "inventory.json"
    old = {}
    if inv_path.exists():
        try:
            for item in json.loads(inv_path.read_text(encoding="utf-8"))["papers"]:
                old[item["path"]] = item["id"]
        except Exception:
            old = {}
    used = set(old.values())
    next_n = 1

    def new_id() -> str:
        nonlocal next_n
        while f"P{next_n:02d}" in used:
            next_n += 1
        pid = f"P{next_n:02d}"
        used.add(pid)
        return pid

    papers = []
    def key(f: Path) -> str:
        # 資料夾模式存相對路徑，整個資料夾搬家後代號仍然對得上
        return str(f.relative_to(folder)) if folder else str(f)

    for f in files:
        pid = old.get(key(f)) or new_id()
        entry = {"id": pid, "file": f.name, "path": key(f), "pages": 0, "chars": 0,
                 "method": "", "title_guess": "", "year_guess": "", "warnings": []}
        try:
            text, pages, method = extract(f)
            entry.update(pages=pages, chars=len(text), method=method,
                         title_guess=guess_title(text), year_guess=guess_year(text))
            if f.suffix.lower() == ".pdf" and pages and len(text) / max(pages, 1) < MIN_CHARS_PER_PAGE:
                entry["warnings"].append("文字很少，可能是掃描檔，需要先 OCR")
            if len(text) < 1500:
                entry["warnings"].append("全文很短，可能只有摘要或抽取失敗")
            (out / "texts" / f"{pid}.txt").write_text(
                f"# {pid} | {f.name}\n\n{text}\n", encoding="utf-8")
        except Exception as exc:
            entry["warnings"].append(f"抽取失敗：{exc}")
        papers.append(entry)

    papers.sort(key=lambda e: e["id"])
    inventory = {
        "generated_at": _dt.datetime.now().isoformat(timespec="seconds"),
        "source_folder": str(folder) if folder else None,
        "output_folder": str(out),
        "count": len(papers),
        "papers": papers,
    }
    inv_path.write_text(json.dumps(inventory, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = ["# 文獻清單（inventory）", "",
             f"共 {len(papers)} 篇。代號用於全部九個步驟的引用，例如 [P03, p.5]。", "",
             "| 代號 | 檔名 | 頁數 | 字元數 | 推測標題 | 警告 |",
             "|---|---|---|---|---|---|"]
    for e in papers:
        title = e["title_guess"].replace("|", "/")
        lines.append(f"| {e['id']} | {e['file'].replace('|', '/')} | {e['pages'] or '-'} | {e['chars']} | "
                     f"{title} | {'；'.join(e['warnings'])} |")
    (out / "inventory.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    total = sum(e["chars"] for e in papers)
    warn = [e for e in papers if e["warnings"]]
    print(f"OK：{len(papers)} 篇，共 {total:,} 字元 → {out}")
    print(f"清單：{out / 'inventory.md'}")
    if warn:
        print(f"注意：{len(warn)} 篇有警告：" + "、".join(f"{e['id']}({e['warnings'][0]})" for e in warn))
    return 0


if __name__ == "__main__":
    sys.exit(main())
