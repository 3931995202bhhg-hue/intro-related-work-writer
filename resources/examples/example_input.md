# 示例输入（虚构，仅用于说明接口）

`/input/case.json`：

```json
{
  "case_id": "demo-001",
  "language": "zh",
  "audience": "领域期刊审稿人",
  "venue": "示例期刊",
  "citation_style": "numeric",
  "materials": ["paper.pdf", "notes.md"],
  "output_contract": {
    "sections": ["研究背景", "相关工作", "研究空白", "贡献"],
    "min_citations": 8,
    "max_words": 1200
  }
}
```

`/input/task.md`：

```
为我的论文写引言与相关工作。
主题：低资源场景下的 X 方法。
要求：说明为什么现有方法在 n<100 时失效；相关工作按技术路线分组；
给出 3 条贡献，每条对应到方法与图表。语言：中文。
```

`/input/notes.md`（节选）：

```
- 数据集 D1 只有 87 条标注样本。
- 基线 B 在 n=50 时 F1 = 0.62，n=500 时 F1 = 0.81。
- 参考文献：A 等（2020）在 D1 上报告 0.87；C 等（2021）指出高噪声下不稳定。
```

调用：

```bash
python3 resources/scripts/init_case.py --input /input --work /app/work
python3 resources/scripts/lint_writing.py --out /app/output --strict
python3 resources/scripts/build_result.py --out /app/output --case-id demo-001
```
