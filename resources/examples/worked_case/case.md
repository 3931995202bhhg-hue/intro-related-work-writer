# 示例案例（worked case）：面向 RAG 的逐论断引用

> **说明**：这是一个*示例*，用于演示本 Skill 的完整产物形态，不是本题任何正式案例的答案。
> 相关工作引用均为**真实文献**（附 arXiv 编号，可逐条核对）；示例中"本文"的方法与数字为**虚构**，
> 在 `evidence.jsonl` 里以 `synthetic` 标注，避免与真实结果混淆。

## 任务

为一篇论文写引言与相关工作。

- 论文主题：让检索增强生成（RAG）的每条论断都能落到具体证据片段（claim-level attribution）
- 受众：NLP 领域期刊审稿人
- 语言：中文
- 要求：相关工作按技术路线分组；研究空白由已引文献的共同限制推出；贡献对得上方法与图表

## 材料

`materials/paper_abstract.md`（虚构的本文摘要与结果）+ `materials/refs.md`（真实文献题录）。

## 用法

```bash
python3 resources/scripts/lint_writing.py --out examples/worked_case --strict
python3 resources/scripts/build_result.py --out examples/worked_case --case-id worked-case-rag-attribution
```
