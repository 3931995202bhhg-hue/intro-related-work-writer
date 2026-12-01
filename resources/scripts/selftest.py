"""End-to-end self-test of the intro-related-work-writer skill scripts.

Runs the three scripts on a synthetic demo case, asserts that a good draft
passes and that three kinds of defect are caught.
"""
import json
import os
import shutil
import subprocess
import sys

PY = sys.executable
SK = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # resources/
SKILL_ROOT = os.path.dirname(SK)
DEMO = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "_selftest_out")
INP = os.path.join(DEMO, "input")
OUT = os.path.join(DEMO, "output")
WORK = os.path.join(DEMO, "work")


def run(args):
    r = subprocess.run([PY] + args, capture_output=True, text=True, encoding="utf-8")
    return r.returncode, r.stdout, r.stderr


def main():
    shutil.rmtree(DEMO, ignore_errors=True)
    os.makedirs(INP, exist_ok=True)
    json.dump({
        "case_id": "demo-001", "language": "zh", "audience": "領域期刊审稿人",
        "venue": "示例期刊", "citation_style": "numeric",
        "materials": ["notes.md"],
        "output_contract": {"sections": ["研究背景", "相关工作", "研究空白", "贡献"],
                            "min_citations": 2, "max_words": 800},
    }, open(os.path.join(INP, "case.json"), "w", encoding="utf-8"), ensure_ascii=False)
    open(os.path.join(INP, "task.md"), "w", encoding="utf-8").write(
        "为论文写引言与相关工作。主题：低资源 X 方法。中文。\n")
    open(os.path.join(INP, "notes.md"), "w", encoding="utf-8").write(
        "- D1 只有 87 条标注样本。\n- 基线 B 在 n=50 时 F1 = 0.62。\n"
        "- A 等（2020）在 D1 上报告 0.87。\n- C 等（2021）指出高噪声下不稳定。\n"
        "- 本文方法在 D1 上达到 0.74。\n")

    code, out, err = run([os.path.join(SK, "scripts/init_case.py"),
                          "--input", INP, "--work", WORK, "--output", OUT])
    print("[init_case] exit", code, out.strip()[:200])
    assert code == 0, err

    ev = [
        {"id": "E1", "type": "number", "text": "D1 只有 87 条标注样本", "source": "notes.md#L1",
         "quote": "D1 只有 87 条标注样本", "confidence": "high"},
        {"id": "E2", "type": "number", "text": "n=50 时 F1 = 0.62", "source": "notes.md#L2",
         "quote": "n=50 时 F1 = 0.62", "confidence": "high"},
        {"id": "E3", "type": "number", "text": "n=500 时 F1 = 0.81", "source": "notes.md#L2",
         "quote": "n=500 时 F1 = 0.81", "confidence": "high"},
        {"id": "E4", "type": "number", "text": "A 等报告 0.87", "source": "notes.md#L3",
         "quote": "在 D1 上报告 0.87", "confidence": "high"},
        {"id": "E5", "type": "number", "text": "本文方法在 D1 上达到 0.74", "source": "table1",
         "quote": "0.74", "confidence": "high"},
    ]
    with open(os.path.join(OUT, "evidence.jsonl"), "w", encoding="utf-8") as fh:
        for e in ev:
            fh.write(json.dumps(e, ensure_ascii=False) + "\n")

    with open(os.path.join(OUT, "citations.csv"), "w", encoding="utf-8") as fh:
        fh.write("key,authors,year,venue,title,source_locator,claim_one_line,route,data_eval,limitation,relation,verification\n")
        fh.write('a2020,"A, B",2020,"示例期刊","A method for X",notes.md#L3,"D1 上 0.87","R1","D1 / F1","假设噪声可忽略","本文含噪重测","from_bibliography"\n')
        fh.write('c2021,"C",2021,"示例期刊","Revisiting X",notes.md#L4,"高噪声不稳定","R2","加噪实验","未覆盖多模态","本文补多模态","from_bibliography"\n')

    open(os.path.join(OUT, "related_work_matrix.md"), "w", encoding="utf-8").write(
        "# 相关工作比较矩阵\n\n"
        "| 路线 | 工作 | 问题设定 | 方法路线 | 数据与评价 | 优势 | 局限 |\n"
        "|---|---|---|---|---|---|---|\n"
        "| R1 | A 等 [[C:a2020]] | n>=500 | 数据增广 | D1/F1 | 提升明显 | 假设噪声可忽略 |\n"
        "| R2 | C 等 [[C:c2021]] | 高噪声 | 鲁棒损失 | 加噪实验 | 有理论线 | 未覆盖多模态 |\n"
        "\n## 分组理由\n\n- R1 与 R2 的分界是监督信号假设不同。\n")

    open(os.path.join(OUT, "gap_chain.md"), "w", encoding="utf-8").write(
        "# 研究空白推导链\n\n"
        "G1: 已引工作 {a2020, c2021} 都在 n>=500 时验证（E3, E4），"
        "未覆盖 n<100 且含噪标签的场景。\n    本文对应 = 图 2 / 表 1\n")

    open(os.path.join(OUT, "contributions.csv"), "w", encoding="utf-8").write(
        "cid,contribution_text,method_locator,result_locator,number,evidence_id,scope_limit\n"
        'C1,"给出 n<100 的统一评测协议",§3.1,表 1,,E1,"n<=100"\n'
        'C2,"把 F1 提升到 0.74",§3.3,表 1 第 2 行,0.74,E5,"单数据集"\n'
        'C3,"给出 R2 失效边界",§4.2,图 3b,,E3,"线性化近似"\n')

    open(os.path.join(OUT, "draft.md"), "w", encoding="utf-8").write(
        "## 研究背景\n\n"
        "在 D1 这类低资源场景中，标注样本只有 87 条（E1），基线 B 在 n=50 时 F1 仅 0.62（E2）。\n"
        "现有方法多在 n=500 时报告结果（E3），其结论无法直接外推到 n<100 的条件。\n\n"
        "## 相关工作\n\n"
        "**路线 R1：数据增广。** A 等 [[C:a2020]] 在 D1 上报告 0.87（E4），但其增广策略假设标签噪声可忽略。\n"
        "**路线 R2：鲁棒损失。** C 等 [[C:c2021]] 指出高噪声下不稳定，但该分析未覆盖多模态输入。\n"
        "两条路线评价口径不同，在 n<100 时无法直接比较。\n\n"
        "## 研究空白\n\n"
        "R1 与 R2 都只在 n=500 时验证（E3, E4），且评价口径不同，无法合并结论。\n"
        "因此 n<100 且含噪标签时哪种路线更稳仍未被回答（作者判断）。\n"
        "本文在 n=50 与 n=500 两档下重跑两条路线，并用同一口径对比（图 2）。\n\n"
        "## 贡献\n\n"
        "C1 给出 n<100 条件下的统一评测协议（§3.1，表 1）。\n"
        "C2 在 D1 上把 F1 提升到 0.74（表 1 第 2 行）。\n"
        "C3 给出 R2 在多模态输入下的失效边界（§4.2，图 3b）。\n")

    open(os.path.join(OUT, "change_log.md"), "w", encoding="utf-8").write(
        "- 初稿：四节结构 + 证据账本 5 条 + 引用 2 条（均为题录核验）\n")

    code, out, err = run([os.path.join(SK, "scripts/lint_writing.py"), "--out", OUT, "--strict"])
    print("[lint good] exit", code)
    print(out[:1000])
    assert code == 0, "good draft should pass lint"

    code, out, err = run([os.path.join(SK, "scripts/build_result.py"),
                          "--out", OUT, "--case-id", "demo-001"])
    print("[build_result] exit", code, out.strip())
    assert code == 0
    res = json.load(open(os.path.join(OUT, "result.json"), encoding="utf-8"))
    assert res["status"] in ("complete", "partial") and res["citations"]["total"] == 2

    # ---- negative tests ----
    bad = os.path.join(DEMO, "bad")
    shutil.copytree(OUT, bad)
    with open(os.path.join(bad, "draft.md"), "a", encoding="utf-8") as fh:
        fh.write("\n近年来，X 受到广泛关注，具有重要的理论意义。\n")
    code, out, err = run([os.path.join(SK, "scripts/lint_writing.py"), "--out", bad, "--strict"])
    rep = json.loads(out)
    print("[lint filler] exit", code, "W1:", sum(1 for w in rep["warnings"] if w["code"] == "W1"))
    assert code == 1 and any(w["code"] == "W1" for w in rep["warnings"])

    with open(os.path.join(bad, "draft.md"), "a", encoding="utf-8") as fh:
        fh.write("另见 [[C:ghost2099]]。\n")
    code, out, err = run([os.path.join(SK, "scripts/lint_writing.py"), "--out", bad])
    rep = json.loads(out)
    print("[lint ghost cite] exit", code, "E3:", sum(1 for e in rep["errors"] if e["code"] == "E3"))
    assert any(e["code"] == "E3" for e in rep["errors"])

    with open(os.path.join(bad, "draft.md"), "a", encoding="utf-8") as fh:
        fh.write("我们把指标提升到 0.993。\n")
    code, out, err = run([os.path.join(SK, "scripts/lint_writing.py"), "--out", bad])
    rep = json.loads(out)
    print("[lint untraced] exit", code, "E7:", sum(1 for e in rep["errors"] if e["code"] == "E7"))
    assert any(e["code"] == "E7" for e in rep["errors"])

    print("\nALL SELF-TESTS PASSED")
    return 0


if __name__ == "__main__":
    sys.exit(main())
