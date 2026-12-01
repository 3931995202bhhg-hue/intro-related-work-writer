#!/usr/bin/env python3
"""build_result.py — assemble /app/output/result.json from the artifacts + lint report.

Usage:
    python3 build_result.py --out /app/output --case-id <case_id> [--status auto|complete|partial|failed]

Never invents scores or content: every count comes from the files on disk.
"""
import argparse
import csv
import json
import os
import sys

try:  # make console output UTF-8 regardless of the host codepage
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass


def read(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/app/output")
    ap.add_argument("--case-id", required=True)
    ap.add_argument("--status", default="auto",
                    choices=["auto", "complete", "partial", "failed"])
    ap.add_argument("--language", default="auto")
    args = ap.parse_args()

    out = args.out
    lint_path = os.path.join(out, "lint_report.json")
    lint = {}
    if os.path.exists(lint_path):
        try:
            lint = json.loads(read(lint_path))
        except json.JSONDecodeError:
            lint = {}

    cites = []
    cpath = os.path.join(out, "citations.csv")
    if os.path.exists(cpath):
        with open(cpath, "r", encoding="utf-8", errors="replace", newline="") as fh:
            cites = [r for r in csv.DictReader(fh) if (r.get("key") or "").strip()]

    verified = sum(1 for c in cites if c.get("verification") == "verified_from_source")
    unverified = sum(1 for c in cites if c.get("verification") == "unverified")

    draft = read(os.path.join(out, "draft.md"))
    lang = args.language
    if lang == "auto":
        lang = "zh" if len([ch for ch in draft if "\u4e00" <= ch <= "\u9fff"]) > 40 else "en"

    checks = {
        "uncited_comparisons": [w["message"] for w in lint.get("warnings", []) if w["code"] == "W2"],
        "untraced_numbers": [e["message"] for e in lint.get("errors", []) if e["code"] == "E7"],
        "filler_hits": [w["message"] for w in lint.get("warnings", []) if w["code"] == "W1"],
        "gap_without_evidence": [e["message"] for e in lint.get("errors", []) if e["code"] == "E5"],
        "contribution_without_locator": [e["message"] for e in lint.get("errors", []) if e["code"] == "E6"],
    }

    artifacts = {}
    for name, key in [("draft.md", "draft"), ("evidence.jsonl", "evidence"),
                      ("citations.csv", "citations"), ("related_work_matrix.md", "matrix"),
                      ("gap_chain.md", "gap_chain"), ("contributions.csv", "contributions"),
                      ("change_log.md", "change_log")]:
        if os.path.exists(os.path.join(out, name)):
            artifacts[key] = name

    sections = {k: bool(v) for k, v in (lint.get("counts", {}).get("sections") and
                                         {s: True for s in lint["counts"]["sections"]} or {}).items()}
    for role in ("background", "related_work", "gap", "contributions"):
        sections.setdefault(role, False)

    if args.status == "auto":
        status = "complete" if lint.get("status") == "pass" and not unverified else "partial"
        if not artifacts.get("draft"):
            status = "failed"

    uncertainty = []
    if unverified:
        uncertainty.append(f"{unverified} 条引用元数据未核验（verification=unverified）")
    if not lint:
        uncertainty.append("lint_report.json 缺失：未执行引用/数字核对")
    missing = os.path.join(os.path.dirname(out.rstrip("/\\")) or ".", "work", "00_missing.md")
    if os.path.exists(missing):
        body = read(missing)
        if "(none detected)" not in body:
            uncertainty.append("work/00_missing.md 中存在材料缺口，详见该文件")

    result = {
        "case_id": args.case_id,
        "status": status,
        "language": lang,
        "artifacts": artifacts,
        "sections": sections,
        "citations": {"total": len(cites), "verified_from_source": verified,
                      "unverified": unverified,
                      "missing_keys": [e["message"] for e in lint.get("errors", []) if e["code"] == "E3"]},
        "checks": checks,
        "lint": {"status": lint.get("status"), "counts": lint.get("counts", {})},
        "human_review": [e["message"] for e in lint.get("errors", [])] if lint else [],
        "uncertainty": uncertainty,
        "limitations": [
            "未做文献检索，仅使用 case 输入中提供的材料",
            "未评估科学正确性，仅保证来源可回溯与引用-论断绑定",
            "引用标记统一为 [[C:key]]，投稿前需按目标期刊样式转换",
        ],
        "change_log": read(os.path.join(out, "change_log.md")).splitlines()[:40],
    }
    with open(os.path.join(out, "result.json"), "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=1)
    print(json.dumps({"case_id": result["case_id"], "status": status,
                      "citations": result["citations"]["total"],
                      "lint": lint.get("status")}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
