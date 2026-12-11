---
disable-model-invocation: true
name: lr9-run
description: 九步驟文獻分析 — 對一個論文資料夾跑完九個提示，最後選擇輸出 Markdown / HTML / DOCX / PPTX
argument-hint: "<論文資料夾> [--format md|html|docx|pptx|all] [--checkpoints | --step-by-step]"
---

First invoke the Skill tool with `skill: "lit-review-9step:lit-review-9step"`. Pass the user's arguments below as its arguments, then follow the loaded skill and its reference files.

Run the full nine-step workflow (workspace → paper cards → steps 1–9 → export) on: $ARGUMENTS

- If no folder or file list is given, ask for one as the skill describes; do not guess a folder.
- If `--format` is given, export in that format at the end without asking again.
- If `--checkpoints` is given, stop after steps 1, 4, 6 and 7 for the user's confirmation; if `--step-by-step` is given, stop after every step.

If the skill or a required file cannot be loaded, report the loading failure and stop; do not substitute this command summary for the skill instructions.
