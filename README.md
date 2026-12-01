# intro-related-work-writer

一个用于论文「引言 + 相关工作」写作的 Agent Skill：**先建证据账本，再写句子；写作者与核对者分离。**

## 它解决什么

| 常见失败 | 本 Skill 的机制 |
|---|---|
| 「近年来受到广泛关注」式空转 | 空转句黑名单 + 背景必须含具体问题与技术约束 |
| 按年份逐篇罗列 | 路线 × 五维度比较矩阵，每条引用必须入矩阵 |
| 「目前尚无研究」式无据空白 | 空白推导链，每条至少 2 条可解析引用 |
| 贡献写的东西结果里没有 | 贡献表强制 method/result locator + evidence_id |
| 数字与材料不一致 / 编造引用 | 证据账本逐字记录 + lint 逐 token 比对 |

## 安装

无需安装第三方库（Python 3.9+ 标准库）。把整个目录放到技能目录即可：

```
<skills-dir>/intro-related-work-writer/
├── SKILL.md
└── resources/
    ├── scripts/{init_case,lint_writing,build_result}.py
    ├── templates/
    ├── reference/
    └── examples/
```

可选：`pdftotext`（poppler）用于 PDF 文本抽取；没有时脚本回退到 `pypdf`/`PyPDF2`，再没有则标记为不可抽取并在 `00_missing.md` 中提示。

## 使用（三步）

```bash
python3 resources/scripts/init_case.py --input /input --work /app/work
# 读 /app/work/00_input.md 与 00_missing.md，按 SKILL.md §3 写四节与五份结构文件
python3 resources/scripts/lint_writing.py --out /app/output --strict
python3 resources/scripts/build_result.py --out /app/output --case-id <case_id>
```

`lint_writing.py` 的退出码：0 = 通过；1 = 有必修错误（`--strict` 时警告也算）。
报告写入 `/app/output/lint_report.json`。

## 输入 / 输出

- 输入：`/input/case.json`、`/input/task.md`、材料（PDF/md/bib/数据）。
- 输出（全部在 `/app/output/`）：`draft.md`、`evidence.jsonl`、`citations.csv`、
  `related_work_matrix.md`、`gap_chain.md`、`contributions.csv`、`result.json`、`change_log.md`。

## 适用范围

- 学科：不限（方法学论文、实验论文、综述性引言均可）。
- 语言：中文 / 英文（标题双语识别）。
- 引用样式：内部统一 `[[C:key]]`，投稿前批量转换为 GB/T 7714、APA、IEEE 等。

## 限制

- 不检索文献，只用给定材料；缺文献时输出 `status=partial` 并标注，不编造。
- 不判断科学结论是否正确，只保证来源可回溯、引用与论断绑定、贡献与图表对齐。
- 引用元数据核验依赖材料中的原文；仅有题录时标记 `from_bibliography`。

## 维护与版本

- 版本：1.0（与 `SKILL.md` 同期）。
- 修改 `lint_writing.py` 的规则集时，同步更新 SKILL.md §4 与 `reference/failure_modes.md`。
- 自查：`python3 resources/scripts/lint_writing.py --help`。
