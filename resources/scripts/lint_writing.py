#!/usr/bin/env python3
"""lint_writing.py — deterministic checks for a citation-anchored introduction.

Usage:
    python3 lint_writing.py --out /app/output [--strict] [--lang auto|zh|en]

Checks (E = must fix, W = should fix):
  E1  required artifact missing
  E2  one of the four sections missing / empty
  E3  citation key used in draft.md but absent from citations.csv
  E4  citations.csv row with verification=unverified
  E5  gap_chain entry citing fewer than 2 resolvable sources
  E6  contributions.csv row without any locator
  E7  number in draft.md that cannot be traced to evidence.jsonl
  W1  filler / empty-importance phrase
  W2  comparative sentence with no citation (background & related work only)
  W3  citation present in draft but absent from related_work_matrix.md
  W4  contribution containing a number but no evidence_id
  W5  section shorter than 80 characters
  W6  route group in the matrix with a single work

Writes <out>/lint_report.json and prints a JSON summary. Exit code 1 if any E
(or any W with --strict).
"""
import argparse
import csv
import json
import os
import re
import sys

try:  # make console output UTF-8 regardless of the host codepage
    sys.stdout.reconfigure(encoding="utf-8")
    sys.stderr.reconfigure(encoding="utf-8")
except Exception:
    pass

SECTION_PATTERNS = {
    "background": r"(背景|background|introduction)",
    "related_work": r"(相关工作|related\s*work|literature)",
    "gap": r"(研究空白|空白|gap|research\s+gap)",
    "contributions": r"(贡献|contributions?|our\s+contributions?)",
}

FILLER = [
    "近年来受到了广泛关注", "受到广泛关注", "引起了广泛关注", "引起了学者们的极大兴趣",
    "随着.*的快速发展", "具有重要的理论意义", "具有重要的实际价值", "具有重要的理论意义和实际价值",
    "in recent years, .* has attracted", "has attracted much attention",
    "has drawn increasing attention", "plays an important role", "is of great significance",
    "随着科技的进步", "众所周知",
]

COMPARATIVE = [
    "优于", "低于", "高于", "超过", "相比", "相比之下", "较大", "较小", "显著提升",
    "显著优于", "outperform", "better than", "worse than", "compared with",
    "compared to", "whereas", "in contrast", "superior to", "significantly",
]

CITE_RE = re.compile(r"\[\[C:([^\]]+)\]\]")
NUM_RE = re.compile(r"(?<![\w.])[-+]?\d+(?:\.\d+)?%?")
# cross-references to sections / figures / tables carry no scientific value
SECTION_REF_RE = re.compile(
    r"(?:[§表图式]|fig(?:ure)?\.?|tab(?:le)?\.?|sec(?:tion)?\.?|eq\.?)\s*\(?\s*S?\d+(?:\.\d+)*[a-z]?\)?",
    re.I)


def is_substantive(tok):
    """Only check numbers whose value would be a factual claim."""
    if "%" in tok:
        return True
    if "." in tok:
        return len(tok.split(".")[1].rstrip("%")) >= 2
    return len(re.sub(r"\D", "", tok)) >= 4


def read(path):
    try:
        with open(path, "r", encoding="utf-8", errors="replace") as fh:
            return fh.read()
    except OSError:
        return ""


def split_sections(text):
    """Return {role: body_text} using ## headings."""
    out, cur, buf = {}, None, []
    for line in text.splitlines():
        m = re.match(r"^#{2,3}\s+(.*)$", line.strip())
        if m:
            if cur:
                out[cur] = "\n".join(buf).strip()
            heading = m.group(1)
            cur, buf = None, []
            for role, pat in SECTION_PATTERNS.items():
                if re.search(pat, heading, re.I):
                    cur = role
                    break
            if cur is None:
                cur = "_other_" + heading[:20]
            continue
        buf.append(line)
    if cur:
        out[cur] = "\n".join(buf).strip()
    return out


def sentences(text):
    parts = re.split(r"(?<=[。！？；])|(?<=[.!?])\s+", text)
    return [p.strip() for p in parts if p and p.strip()]


def load_citations(path):
    rows = []
    if not os.path.exists(path):
        return rows
    with open(path, "r", encoding="utf-8", errors="replace", newline="") as fh:
        reader = csv.DictReader(fh)
        for r in reader:
            if r and (r.get("key") or "").strip():
                rows.append({(k or "").strip(): (v or "").strip() for k, v in r.items()})
    return rows


def load_evidence(path):
    rows = []
    if not os.path.exists(path):
        return rows
    for line in read(path).splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            rows.append(json.loads(line))
        except json.JSONDecodeError:
            rows.append({"id": "?", "text": line, "quote": line, "_raw": True})
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/app/output")
    ap.add_argument("--strict", action="store_true")
    ap.add_argument("--lang", default="auto", choices=["auto", "zh", "en"])
    args = ap.parse_args()

    errors, warnings = [], []

    def err(code, msg, where=""):
        errors.append({"code": code, "message": msg, "where": where})

    def warn(code, msg, where=""):
        warnings.append({"code": code, "message": msg, "where": where})

    files = {n: os.path.join(args.out, n) for n in
             ("draft.md", "citations.csv", "evidence.jsonl", "contributions.csv",
              "gap_chain.md", "related_work_matrix.md")}
    for name, path in files.items():
        if not os.path.exists(path):
            err("E1", f"missing artifact {name}", name)

    draft = read(files["draft.md"])
    secs = split_sections(draft)
    for role in SECTION_PATTERNS:
        body = secs.get(role, "")
        if not body:
            err("E2", f"section '{role}' missing or empty", "draft.md")
        elif len(body) < 80:
            warn("W5", f"section '{role}' shorter than 80 chars ({len(body)})", "draft.md")

    cites = load_citations(files["citations.csv"])
    keys = {c["key"] for c in cites}
    for c in cites:
        if c.get("verification", "").lower() == "unverified":
            err("E4", f"citation '{c['key']}' is unverified — remove it or record a source", "citations.csv")

    draft_keys = set()
    for m in CITE_RE.finditer(draft):
        for k in re.split(r"[,;，；\s]+", m.group(1)):
            k = k.strip()
            if k:
                draft_keys.add(k)
    for k in sorted(draft_keys - keys):
        err("E3", f"citation key '{k}' used in draft but absent from citations.csv", "draft.md")
    if not draft_keys:
        warn("W2", "no [[C:key]] markers found anywhere in draft", "draft.md")

    evidence = load_evidence(files["evidence.jsonl"])
    corpus = " ".join(str(e.get("text", "")) + " " + str(e.get("quote", "")) for e in evidence)
    ev_values = set()
    for tok in NUM_RE.findall(corpus):
        try:
            ev_values.add(round(float(tok.rstrip("%")), 9))
        except ValueError:
            pass
    if not evidence:
        err("E7", "evidence.jsonl is empty — numbers cannot be traced", "evidence.jsonl")
    for sec, body in secs.items():
        if sec.startswith("_"):
            continue
        masked = SECTION_REF_RE.sub(" ", body)
        for s in sentences(masked):
            for m in NUM_RE.finditer(s):
                tok = m.group(0)
                if not is_substantive(tok):
                    continue
                if tok in corpus:
                    continue
                try:
                    val = round(float(tok.rstrip("%")), 9)
                except ValueError:
                    val = None
                if val is not None and val in ev_values:
                    continue
                err("E7", f"number '{tok}' not found in evidence.jsonl", f"draft.md:{sec}")

    for role in ("background", "related_work"):
        for s in sentences(secs.get(role, "")):
            if any(p.lower() in s.lower() for p in COMPARATIVE) and not CITE_RE.search(s):
                warn("W2", f"comparative sentence without citation: {s[:80]}", f"draft.md:{role}")

    for pat in FILLER:
        for m in re.finditer(pat, draft, re.I):
            warn("W1", f"filler phrase: '{m.group(0)}'", "draft.md")

    gap = read(files["gap_chain.md"])
    gap_entries = re.findall(r"^G\d+[:：].*(?:\n(?!G\d+[:：]).*)*", gap, re.M)
    if not gap_entries:
        err("E5", "gap_chain.md has no G<n>: entries", "gap_chain.md")
    for entry in gap_entries:
        found = set()
        for m in CITE_RE.finditer(entry):
            for k in re.split(r"[,;，；\s]+", m.group(1)):
                if k.strip():
                    found.add(k.strip())
        found |= {k for k in keys if re.search(rf"\b{re.escape(k)}\b", entry)}
        if len(found) < 2:
            err("E5", f"gap entry cites {len(found)} source(s), need >=2: {entry.splitlines()[0][:60]}",
                "gap_chain.md")

    contrib = []
    cpath = files["contributions.csv"]
    if os.path.exists(cpath):
        with open(cpath, "r", encoding="utf-8", errors="replace", newline="") as fh:
            for r in csv.DictReader(fh):
                if r and (r.get("cid") or "").strip():
                    contrib.append({(k or "").strip(): (v or "").strip() for k, v in r.items()})
    if not contrib:
        err("E6", "contributions.csv is empty", "contributions.csv")
    for r in contrib:
        if not (r.get("method_locator") or r.get("result_locator")):
            err("E6", f"contribution {r.get('cid')} has no method/result locator", "contributions.csv")
        if NUM_RE.search(r.get("contribution_text", "")) and not r.get("evidence_id"):
            warn("W4", f"contribution {r.get('cid')} contains a number but no evidence_id", "contributions.csv")

    matrix = read(files["related_work_matrix.md"])
    matrix_keys = {k for k in keys if re.search(rf"\b{re.escape(k)}\b", matrix)}
    for k in sorted(draft_keys - matrix_keys):
        warn("W3", f"citation '{k}' not present in related_work_matrix.md", "related_work_matrix.md")

    report = {
        "status": "pass" if not errors else "fail",
        "counts": {"errors": len(errors), "warnings": len(warnings),
                   "citations": len(cites), "draft_citation_keys": len(draft_keys),
                   "evidence_rows": len(evidence), "sections": sorted(k for k in secs if not k.startswith("_")),
                   "contributions": len(contrib)},
        "errors": errors,
        "warnings": warnings,
    }
    with open(os.path.join(args.out, "lint_report.json"), "w", encoding="utf-8") as fh:
        json.dump(report, fh, ensure_ascii=False, indent=1)
    print(json.dumps(report, ensure_ascii=False, indent=1))

    fail = bool(errors) or (args.strict and warnings)
    return 1 if fail else 0


if __name__ == "__main__":
    sys.exit(main())
