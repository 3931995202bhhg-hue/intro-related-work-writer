#!/usr/bin/env python3
"""init_case.py — read the case inputs, build the work skeleton, list what is missing.

Usage:
    python3 init_case.py --input /input --work /app/work [--output /app/output]

Reads (if present):
    <input>/case.json      case metadata (keys are read as-is; no assumed schema)
    <input>/task.md        task statement
    <input>/**             papers, drafts, bibliographies, data

Writes:
    <work>/00_input.md     condensed fact sheet: metadata keys, task constraints, material inventory
    <work>/00_missing.md   missing-but-needed items, each with the concrete consequence
    <work>/00_materials.json  machine-readable inventory
    <output>/              output directory skeleton (evidence.jsonl etc. are created empty)

Standard library only. Never invents content: absent files are reported, not filled.
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys

try:  # make console output UTF-8 regardless of the host codepage
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

TEXT_EXT = {".md", ".txt", ".tex", ".csv", ".json", ".bib", ".yaml", ".yml", ".rst"}


def read_text(path, limit=200000):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()[:limit]
    except OSError:
        return ""


def pdf_text(path):
    """Best-effort PDF text extraction. Returns (text, method) or ("", "unavailable")."""
    exe = shutil.which("pdftotext")
    if exe:
        try:
            out = subprocess.run([exe, "-layout", path, "-"], capture_output=True,
                                 text=True, timeout=120)
            if out.returncode == 0 and out.stdout.strip():
                return out.stdout, "pdftotext"
        except (OSError, subprocess.SubprocessError):
            pass
    try:
        from pypdf import PdfReader  # optional
        reader = PdfReader(path)
        chunks = [(p.extract_text() or "") for p in reader.pages]
        text = "\n".join(chunks)
        if text.strip():
            return text, "pypdf"
    except Exception:
        pass
    try:
        import PyPDF2  # legacy fallback
        reader = PyPDF2.PdfReader(path)
        text = "\n".join((p.extract_text() or "") for p in reader.pages)
        if text.strip():
            return text, "PyPDF2"
    except Exception:
        pass
    return "", "unavailable"


def inventory(root):
    rows = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if not d.startswith("."))
        for name in sorted(filenames):
            if name.startswith("."):
                continue
            path = os.path.join(dirpath, name)
            rel = os.path.relpath(path, root)
            ext = os.path.splitext(name)[1].lower()
            size = os.path.getsize(path)
            entry = {"path": rel, "bytes": size, "ext": ext}
            if ext == ".pdf":
                text, method = pdf_text(path)
                entry.update(kind="pdf", text_chars=len(text), extractor=method,
                             text_head=text[:1200])
            elif ext in TEXT_EXT:
                text = read_text(path)
                entry.update(kind="text", text_chars=len(text), extractor="direct",
                             text_head=text[:1200])
            else:
                entry.update(kind="other", text_chars=0, extractor="none", text_head="")
            rows.append(entry)
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", default="/input")
    ap.add_argument("--work", default="/app/work")
    ap.add_argument("--output", default="/app/output")
    args = ap.parse_args()

    os.makedirs(args.work, exist_ok=True)
    os.makedirs(args.output, exist_ok=True)

    case = {}
    case_path = os.path.join(args.input, "case.json")
    if os.path.exists(case_path):
        try:
            case = json.loads(read_text(case_path) or "{}")
        except json.JSONDecodeError as exc:
            case = {"_parse_error": str(exc)}

    case_id = (case.get("case_id") or case.get("id") or case.get("caseId"))
    if not case_id:
        digest = hashlib.sha1(json.dumps(case, sort_keys=True).encode()).hexdigest()[:10]
        case_id = "case-" + digest

    task_md = ""
    for name in ("task.md", "TASK.md", "task.txt"):
        p = os.path.join(args.input, name)
        if os.path.exists(p):
            task_md = read_text(p)
            break

    mats = inventory(args.input)

    # --- input sheet ---
    lines = [f"# Input sheet — {case_id}", ""]
    lines.append("## case.json keys")
    if case:
        for k, v in case.items():
            sv = json.dumps(v, ensure_ascii=False)
            lines.append(f"- `{k}`: {sv[:600]}")
    else:
        lines.append("- (no case.json found)")
    lines += ["", "## task.md", task_md.strip()[:6000] if task_md else "(no task.md found)"]
    lines += ["", "## Materials"]
    for m in mats:
        note = ""
        if m["kind"] == "pdf":
            note = f"extractor={m['extractor']} text_chars={m['text_chars']}"
        elif m["kind"] == "text":
            note = f"text_chars={m['text_chars']}"
        lines.append(f"- `{m['path']}` ({m['bytes']} B) {note}")
    lines += ["", "## Case id", f"`{case_id}` (source: {'case.json' if case.get('case_id') or case.get('id') else 'derived hash'})"]
    with open(os.path.join(args.work, "00_input.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    # --- missing items ---
    missing = []
    if not case:
        missing.append(("case.json", "无法确定受众/语言/格式约束；按 task.md 与通用默认值写作，并在 result.json 的 uncertainty 标注"))
    if not task_md:
        missing.append(("task.md", "体裁、篇幅、必须覆盖要素未知；按『背景/相关工作/空白/贡献』四节通用结构写作并声明为默认"))
    pdfs = [m for m in mats if m["kind"] == "pdf"]
    unreadable = [m["path"] for m in pdfs if m["text_chars"] < 500]
    if unreadable:
        missing.append(("PDF 文本抽取失败: " + ", ".join(unreadable),
                        "无法逐字引证；相关论断只能标 from_bibliography 或 unverified，related work 覆盖会下降"))
    has_bib = any(m["ext"] == ".bib" or "reference" in m["path"].lower() for m in mats)
    if not has_bib and not pdfs:
        missing.append(("参考文献/原文", "文献库为空：不得编造引用；相关工作只能基于给定材料，result.json.status=partial"))
    md_lines = ["# Missing / needs human confirmation", ""]
    if missing:
        for i, (what, why) in enumerate(missing, 1):
            md_lines += [f"**M{i}. {what}**", f"- 后果：{why}", "- 处置：见 SKILL.md §7 异常处理", ""]
    else:
        md_lines.append("(none detected)")
    with open(os.path.join(args.work, "00_missing.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(md_lines) + "\n")

    with open(os.path.join(args.work, "00_materials.json"), "w", encoding="utf-8") as fh:
        json.dump({"case_id": case_id, "case": case, "task_md": task_md,
                   "materials": mats}, fh, ensure_ascii=False, indent=1)

    # --- output skeleton ---
    for name, header in [
        ("evidence.jsonl", None),
        ("citations.csv", "key,authors,year,venue,title,source_locator,claim_one_line,route,data_eval,limitation,relation,verification\n"),
        ("contributions.csv", "cid,contribution_text,method_locator,result_locator,number,evidence_id,scope_limit\n"),
        ("related_work_matrix.md", "# 相关工作比较矩阵\n\n| 路线 | 工作 | 问题设定 | 方法路线 | 数据与评价 | 优势 | 局限 |\n|---|---|---|---|---|---|---|\n"),
        ("gap_chain.md", "# 研究空白推导链\n\n"),
        ("draft.md", "## 研究背景\n\n## 相关工作\n\n## 研究空白\n\n## 贡献\n"),
        ("change_log.md", "# 变更记录\n\n"),
    ]:
        p = os.path.join(args.output, name)
        if os.path.exists(p):
            continue
        with open(p, "w", encoding="utf-8") as fh:
            if header:
                fh.write(header)

    print(json.dumps({"case_id": case_id, "materials": len(mats),
                      "pdfs": len(pdfs), "missing": len(missing),
                      "work": args.work, "output": args.output}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
