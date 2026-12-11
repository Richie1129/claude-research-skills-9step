#!/usr/bin/env python3
"""顯示九步驟分析的進度，方便中斷後接著做。

用法：python3 status.py <workspace>   （workspace 是 _litreview 資料夾）
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from steps import STEPS  # noqa: E402


def main() -> int:
    if len(sys.argv) != 2:
        print(__doc__)
        return 2
    ws = Path(sys.argv[1]).expanduser().resolve()
    inv = ws / "inventory.json"
    if not inv.exists():
        print(f"{ws} 還沒有 inventory.json，請先跑 prepare_corpus.py")
        return 1
    papers = json.loads(inv.read_text(encoding="utf-8"))["papers"]
    ids = [p["id"] for p in papers]
    cards = {p.stem for p in (ws / "cards").glob("P*.md")}
    missing_cards = [i for i in ids if i not in cards]
    print(f"文獻：{len(ids)} 篇；論文卡片：{len(ids) - len(missing_cards)}/{len(ids)}")
    if missing_cards:
        print("  還沒做卡片：" + "、".join(missing_cards))
    next_step = None
    for s in STEPS:
        f = ws / "steps" / s["file"]
        done = f.exists() and f.stat().st_size > 200
        mark = "✓" if done else "○"
        print(f"{mark} 步驟 {s['n']}：{s['zh']}（{s['en']}）")
        if not done and next_step is None:
            next_step = s
    exports = sorted((ws / "exports").glob("*")) if (ws / "exports").exists() else []
    if exports:
        print("已輸出：" + "、".join(e.name for e in exports))
    if missing_cards:
        print("下一步：先補齊論文卡片")
    elif next_step:
        print(f"下一步：步驟 {next_step['n']}（references/{next_step['ref']}）")
    else:
        print("九個步驟都完成了，可以輸出報告（render_report.py）。")
    return 0


if __name__ == "__main__":
    sys.exit(main())
