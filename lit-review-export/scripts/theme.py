"""讀取報告外觀設定（顏色、字型）。預設是 ../theme/theme.json。"""
from __future__ import annotations

import json
from pathlib import Path

DEFAULT_THEME = Path(__file__).resolve().parent.parent / "theme" / "theme.json"
REQUIRED_COLORS = ["background", "surface", "line", "text", "text_secondary", "muted",
                   "subtle", "accent", "accent_text", "accent_soft", "warn_soft", "warn"]


def load_theme(path: str | Path | None = None) -> dict:
    p = Path(path).expanduser() if path else DEFAULT_THEME
    data = json.loads(p.read_text(encoding="utf-8"))
    base = json.loads(DEFAULT_THEME.read_text(encoding="utf-8")) if p != DEFAULT_THEME else {}
    # 自訂主題缺的欄位用預設值補上
    for key in ("fonts", "colors", "sizes"):
        merged = dict(base.get(key, {}))
        merged.update(data.get(key, {}))
        data[key] = merged
    for c in REQUIRED_COLORS:
        v = data["colors"].get(c, "")
        if len(v) != 6 or any(ch not in "0123456789abcdefABCDEF" for ch in v):
            raise ValueError(f"主題顏色 {c} 必須是 6 位十六進位（不含 #），目前是 {v!r}")
    return data


def rgb(theme: dict, name: str) -> tuple[int, int, int]:
    h = theme["colors"][name]
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def css_font_stack(theme: dict, kind: str = "body") -> str:
    f = theme["fonts"]
    names = [f[kind]] + list(f.get("fallback", []))
    return ",".join(n if n in ("serif", "sans-serif", "monospace") else f'"{n}"' for n in names)
