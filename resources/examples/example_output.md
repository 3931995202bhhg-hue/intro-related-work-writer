# 示例输出（**示意，非真实结果**）

> 本文件仅用于说明接口与产物形态，内容为虚构示例，**不得**当作任何正式案例的答案提交。

## draft.md（节选）

```markdown
## 研究背景

在 D1 这类低资源场景中，标注样本只有 87 条（E1），而基线 B 在该规模下的 F1 仅 0.62（E2）。
现有方法通常在 n≥500 时报告结果（E3），其结论无法直接外推到 n<100 的条件。
若这一差距不解决，下游部署只能依赖更大规模的标注，训练成本随 n 线性上升（E4）。

## 相关工作

**路线 R1：数据增广。** A 等 [[C:a2020]] 在 D1 上把 F1 提升到 0.87，但其增广策略假设噪声可忽略；当标签噪声超过 10% 时增益消失（E5）。
**路线 R2：鲁棒损失。** C 等 [[C:c2021]] 指出高噪声下不稳定，并给出线性化近似下的失效条件；该分析未覆盖多模态输入（E6）。
两条路线在评价口径上不可比：R1 报告 F1，R2 报告 AUROC（E7）。

## 研究空白

R1 与 R2 都只在 n≥500 时验证（E3, E5），且二者的评价口径不同，无法直接合并结论（E7）。
因此，"n<100 且含噪标签时哪种路线更稳" 仍未被回答（作者判断）。
本文在 n=50/100 两档下重跑两条路线，并用同一口径对比（图 2）。

## 贡献

C1 给出 n<100 条件下的统一评测协议（§3.1，表 1）。
C2 在 D1 上把 F1 从 0.62 提升到 0.74（表 1 第 2 行，E8）。
C3 给出 R2 在多模态输入下失效的边界条件（§4.2，图 3b）。
```

## citations.csv（节选）

```csv
key,authors,year,venue,title,source_locator,claim_one_line,route,data_eval,limitation,relation,verification
a2020,"A, B",2020,"示例期刊","A method for X",notes.md#L3,"在 D1 上报告 0.87","R1","D1 / F1","假设噪声可忽略","本文在含噪设置下重测","from_bibliography"
c2021,"C",2021,"示例期刊","Revisiting X",notes.md#L4,"高噪声下不稳定","R2","加噪实验","未覆盖多模态","本文补多模态实验","from_bibliography"
```

## gap_chain.md（节选）

```
G1: 已引工作 {a2020, c2021} 在 n≥500 时验证（E3, E5）
    未覆盖场景 = n<100 且含噪标签
    本文对应 = 图 2 / 表 1
```

## result.json（节选）

```json
{
  "case_id": "demo-001",
  "status": "partial",
  "language": "zh",
  "sections": {"background": true, "related_work": true, "gap": true, "contributions": true},
  "citations": {"total": 2, "verified_from_source": 0, "unverified": 0, "missing_keys": []},
  "uncertainty": ["2 条引用仅有题录信息，未核验原文"],
  "limitations": ["未做文献检索，仅使用给定材料"]
}
```

## 运行痕迹（示意）

```
$ python3 resources/scripts/lint_writing.py --out /app/output
{"status": "pass", "counts": {"errors": 0, "warnings": 0, "citations": 2, ...}}
```
