#!/usr/bin/env python3
"""端對端煙霧測試：不需要網路，也不需要 Claude。

1. 用 tests/fixtures/papers（5 篇虛構測試論文：3 PDF、1 DOCX、1 TXT）跑 prepare_corpus.py，
   檢查代號、頁碼標記與 inventory。
2. 用 examples/feedback-literacy-demo/_litreview（一次真實的九步驟輸出）跑 render_report.py --format all，
   檢查四種格式都能被打開：
   - Markdown：九個步驟標題與三個附錄都在
   - HTML：標籤正確配對、九個步驟 section 都在
   - DOCX：python-docx 可開啟、九個步驟 Heading 1 都在
   - PPTX：python-pptx 可開啟、每一步都有章節頁
   - 若系統有 LibreOffice，再把 DOCX 與 PPTX 轉成 PDF，確認真的能被 Office 類軟體開啟
3. 檢查兩份 steps.py 一致、plugin.json 與 marketplace.json 的版本一致。
4. 檢查 arXiv 範例（examples/llm-feedback-arxiv）的四種輸出、預覽圖都在，且沒有附上論文文字檔；
   檢查表格欄寬依內容分配、source_note 會出現在封面與 AI 使用揭露、Markdown 標題不帶「#」。

用法：python3 tests/smoke_test.py
"""
from __future__ import annotations

import html.parser
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PREP = ROOT / "lit-review-9step" / "scripts" / "prepare_corpus.py"
STATUS = ROOT / "lit-review-9step" / "scripts" / "status.py"
RENDER = ROOT / "lit-review-export" / "scripts" / "render_report.py"
FIXTURES = ROOT / "tests" / "fixtures" / "papers"
DEMO_WS = ROOT / "examples" / "feedback-literacy-demo" / "_litreview"

failures: list[str] = []


def check(cond: bool, msg: str) -> None:
    print(("  ✓ " if cond else "  ✗ ") + msg)
    if not cond:
        failures.append(msg)


def run(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *args], capture_output=True, text=True)


class TagChecker(html.parser.HTMLParser):
    VOID = {"meta", "br", "hr", "img", "link", "input"}

    def __init__(self):
        super().__init__()
        self.stack: list[str] = []
        self.errors: list[str] = []
        self.sections: list[str] = []

    def handle_starttag(self, tag, attrs):
        if tag == "section":
            self.sections.append(dict(attrs).get("id", ""))
        if tag == "ul" and self.stack and self.stack[-1] in ("ul", "ol"):
            self.errors.append("<ul> 直接放在 <ul>/<ol> 裡（應放在 <li> 裡）")
        if tag not in self.VOID:
            self.stack.append(tag)

    def handle_endtag(self, tag):
        if tag in self.VOID:
            return
        if not self.stack or self.stack[-1] != tag:
            self.errors.append(f"標籤不配對：</{tag}>，目前開著 {self.stack[-3:]}")
            if tag in self.stack:
                while self.stack and self.stack.pop() != tag:
                    pass
        else:
            self.stack.pop()


def test_prepare(tmp: Path) -> None:
    print("1. prepare_corpus.py")
    papers = tmp / "papers"
    shutil.copytree(FIXTURES, papers)
    r = run(str(PREP), str(papers))
    check(r.returncode == 0, f"執行成功（{r.stdout.strip().splitlines()[0] if r.stdout else r.stderr}）")
    ws = papers / "_litreview"
    inv = json.loads((ws / "inventory.json").read_text(encoding="utf-8"))
    check(inv["count"] == 5, "找到 5 篇")
    check([p["id"] for p in inv["papers"]] == ["P01", "P02", "P03", "P04", "P05"], "代號 P01–P05")
    check(all(not p["warnings"] for p in inv["papers"]), "沒有抽取警告")
    p1 = (ws / "texts" / "P01.txt").read_text(encoding="utf-8")
    check("[[p.1]]" in p1 and "[[p.2]]" in p1, "PDF 有頁碼標記")
    check("chatbot" in (ws / "texts" / "P04.txt").read_text(encoding="utf-8"), "DOCX 文字抽取成功")
    check(all(not Path(p["path"]).is_absolute() for p in inv["papers"]), "資料夾模式存相對路徑")
    # 重跑不打亂代號；新增檔案拿到新代號
    (papers / "A0-new.txt").write_text("New paper title for testing\n" + "text " * 400, encoding="utf-8")
    run(str(PREP), str(papers))
    inv2 = json.loads((ws / "inventory.json").read_text(encoding="utf-8"))
    ids = {p["path"]: p["id"] for p in inv2["papers"]}
    check(ids["P1-chen2021.pdf"] == "P01" and ids["A0-new.txt"] == "P06", "重跑保留舊代號，新檔案拿到 P06")
    r = run(str(STATUS), str(ws))
    check(r.returncode == 0 and "論文卡片：0/6" in r.stdout, "status.py 正確顯示進度")
    r = run(str(PREP), str(tmp / "nope"))
    check(r.returncode != 0, "資料夾不存在時回報錯誤")


def test_render(tmp: Path) -> None:
    print("2. render_report.py --format all")
    ws = tmp / "_litreview"
    shutil.copytree(DEMO_WS, ws, ignore=shutil.ignore_patterns("exports"))
    out = tmp / "exports"
    r = run(str(RENDER), str(ws), "--format", "all", "--out-dir", str(out), "--name", "report")
    check(r.returncode == 0, "執行成功" + ("" if r.returncode == 0 else f"：{r.stderr[-500:]}"))
    md = (out / "report.md").read_text(encoding="utf-8")
    check(all(f"步驟 {n}｜" in md for n in range(1, 10)), "Markdown：九個步驟都在")
    check(all(t in md for t in ["人工檢核清單", "AI 使用揭露", "文獻清單"]), "Markdown：三個附錄都在")

    checker = TagChecker()
    checker.feed((out / "report.html").read_text(encoding="utf-8"))
    check(not checker.errors and not checker.stack[2:], "HTML：標籤正確配對" + (f"（{checker.errors[:2]}）" if checker.errors else ""))
    check(all(f"step-{n}" in checker.sections for n in range(1, 10)), "HTML：九個步驟 section 都在")

    import docx  # type: ignore

    d = docx.Document(str(out / "report.docx"))
    h1 = [p.text for p in d.paragraphs if p.style.name == "Heading 1"]
    check(sum(t.startswith("步驟") for t in h1) == 9, f"DOCX：9 個步驟標題（共 {len(h1)} 個 Heading 1）")
    check(len(d.tables) >= 5, f"DOCX：表格 {len(d.tables)} 個")

    from pptx import Presentation  # type: ignore

    prs = Presentation(str(out / "report.pptx"))
    titles = [s.shapes.title.text_frame.text if s.shapes.title is not None else "" for s in prs.slides]
    check(all(any(t.startswith(f"步驟 {n}｜") for t in titles) for n in range(1, 10)), f"PPTX：九個章節頁（共 {len(titles)} 張）")
    check(any("文獻清單" in t for t in titles), "PPTX：有文獻清單頁")

    test_theme(out)

    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if soffice:
        pdf_dir = tmp / "pdf"
        for name in ("report.docx", "report.pptx"):
            subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", str(pdf_dir), str(out / name)],
                           capture_output=True, timeout=240)
            pdf = pdf_dir / (Path(name).stem + ".pdf")
            ok = pdf.exists() and pdf.stat().st_size > 10_000
            check(ok, f"LibreOffice 能開啟並轉出 {name} → PDF")
            if pdf.exists():
                pdf.unlink()
    else:
        print("  - 沒有 LibreOffice，略過 PDF 轉換檢查")

    r = run(str(RENDER), str(ws), "--format", "rtf")
    check(r.returncode != 0, "不支援的格式會回報錯誤")


def test_theme(out: Path) -> None:
    """四種格式都套用 theme.json：Noto Serif TC 字型、米白底、深色文字、陶土色重點。"""
    import zipfile

    theme = json.loads((ROOT / "lit-review-export/theme/theme.json").read_text(encoding="utf-8"))
    font, c = theme["fonts"]["body"], theme["colors"]
    check(font == "Noto Serif TC", "主題字型是 Noto Serif TC")
    brand_words = ["anthropic", "claude.ai/logo"]

    md = (out / "report.md").read_text(encoding="utf-8")
    check(md.startswith("---\n") and f"mainfont: {font}" in md.split("---")[1], "Markdown：前置資料寫明字型")

    page = (out / "report.html").read_text(encoding="utf-8")
    check("fonts.googleapis.com/css2?family=Noto+Serif+TC" in page, "HTML：載入 Google Fonts 的 Noto Serif TC")
    check(f'"{font}"' in page and "serif" in page, "HTML：字型堆疊以 Noto Serif TC 開頭並有 serif 備援")
    check(all("#" + c[k] in page for k in ("background", "text", "accent")), "HTML：米白底、深色文字、陶土色都在")
    check("#2457a6" not in page.lower(), "HTML：舊的藍色主題已移除")

    with zipfile.ZipFile(out / "report.docx") as z:
        doc_xml = z.read("word/document.xml").decode("utf-8")
        styles = z.read("word/styles.xml").decode("utf-8")
    check(f'w:eastAsia="{font}"' in styles and f'w:ascii="{font}"' in styles, "DOCX：樣式的中英文字型都是 Noto Serif TC")
    check("majorHAnsi" not in styles.split('w:styleId="Heading1"')[1].split("</w:style>")[0],
          "DOCX：標題樣式不再沿用範本的佈景主題字型")
    check(f'w:color="{c["background"]}"' in doc_xml, "DOCX：頁面底色是米白")
    check(f'w:fill="{c["surface"]}"' in doc_xml, "DOCX：表頭用暖灰底")
    check(c["accent"] in styles, "DOCX：標題下方是陶土色線")

    with zipfile.ZipFile(out / "report.pptx") as z:
        slides = [z.read(n).decode("utf-8") for n in z.namelist() if n.startswith("ppt/slides/slide") and n.endswith(".xml")]
    all_xml = "".join(slides)
    check(all(f'typeface="{font}"' in x for x in slides), "PPTX：每張投影片的文字都用 Noto Serif TC")
    check(all(f'val="{c["background"]}"' in x or f'val="{c["accent_soft"]}"' in x for x in slides), "PPTX：每張投影片都有主題底色")
    check(f'val="{c["accent"]}"' in all_xml and f'val="{c["text"]}"' in all_xml, "PPTX：陶土色重點與深色文字")
    check("Calibri" not in all_xml and "Microsoft JhengHei" not in all_xml, "PPTX：沒有殘留舊字型")

    joined = (md + page + doc_xml + all_xml).lower()
    check(not any(w in joined for w in brand_words), "四種輸出都沒有公司名稱或標誌")


def test_manifests() -> None:
    print("3. manifests")
    a = (ROOT / "lit-review-9step/scripts/steps.py").read_text(encoding="utf-8")
    b = (ROOT / "lit-review-export/scripts/steps.py").read_text(encoding="utf-8")
    check(a == b, "兩份 steps.py 一致")
    plugin = json.loads((ROOT / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    market = json.loads((ROOT / ".claude-plugin/marketplace.json").read_text(encoding="utf-8"))
    check(plugin["version"] == market["plugins"][0]["version"], "plugin.json 與 marketplace.json 版本一致")
    for skill in plugin["skills"]:
        check((ROOT / skill / "SKILL.md").exists(), f"{skill}/SKILL.md 存在")
    refs = sorted((ROOT / "lit-review-9step/references").glob("0*.md"))
    check(len(refs) == 9, "九個步驟參考檔都在")


def test_examples(tmp: Path) -> None:
    print("4. arXiv 範例與 v0.3.0 修正")
    ex = ROOT / "examples" / "llm-feedback-arxiv"
    exports = ex / "_litreview" / "exports"
    check(all((exports / f"llm-feedback-report.{e}").exists() for e in ("md", "html", "docx", "pptx")),
          "arXiv 範例的四種輸出都在")
    check(all((ex / "previews" / f).exists() for f in ("html-cover.png", "html-step7.png", "docx-pages.png", "pptx-slides.png")),
          "README 用到的預覽圖都在")
    check(not (ex / "_litreview" / "texts").exists() and not list(ex.rglob("*.pdf")), "沒有附上論文全文或 PDF")
    cards = sorted((ex / "_litreview" / "cards").glob("P*.md"))
    check(len(cards) == 10, f"10 張論文卡片（{len(cards)}）")

    import importlib.util
    spec = importlib.util.spec_from_file_location("render_report", RENDER)
    rr = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(RENDER.parent))
    spec.loader.exec_module(rr)
    w = rr.column_widths([["代號", "主要發現"], ["P01", "較長的一段說明文字" * 6]], 10_000_000)
    check(sum(w) == 10_000_000 and w[1] > 3 * w[0], f"表格欄寬依內容分配（{w}）")
    check(rr.clean_source_note("來源說明：只有摘錄") == "只有摘錄", "source_note 去掉重複的「來源說明：」")

    ws = tmp / "_litreview"
    shutil.copytree(DEMO_WS, ws, ignore=shutil.ignore_patterns("exports", "texts"))
    meta = json.loads((ws / "report.meta.json").read_text(encoding="utf-8"))
    meta["source_note"] = "P02 只有閱讀筆記。"
    (ws / "report.meta.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
    r = run(str(RENDER), str(ws), "--format", "md,html", "--name", "t")
    md = (ws / "exports" / "t.md").read_text(encoding="utf-8") if r.returncode == 0 else ""
    page = (ws / "exports" / "t.html").read_text(encoding="utf-8") if r.returncode == 0 else ""
    check("- **來源說明**：P02 只有閱讀筆記。" in md and md.count("P02 只有閱讀筆記。") == 2,
          "source_note 出現在封面與 AI 使用揭露")
    check("P02 只有閱讀筆記。" in page, "HTML 也顯示 source_note")

    src = tmp / "mdpapers"
    src.mkdir()
    (src / "2401.00001.md").write_text("# A Study of Feedback in Large Courses\n\nAbstract text.\n", encoding="utf-8")
    r = run(str(PREP), str(src))
    inv = json.loads((src / "_litreview" / "inventory.json").read_text(encoding="utf-8")) if r.returncode == 0 else {"papers": [{}]}
    check(inv["papers"][0].get("title_guess") == "A Study of Feedback in Large Courses", "Markdown 檔的標題不帶「#」")


def main() -> int:
    with tempfile.TemporaryDirectory() as t:
        tmp = Path(t)
        test_prepare(tmp / "a")
        test_render(tmp / "b")
        test_manifests()
        test_examples(tmp / "c")
    print()
    if failures:
        print(f"失敗 {len(failures)} 項")
        return 1
    print("全部通過")
    return 0


if __name__ == "__main__":
    sys.exit(main())
