---
name: intro-related-work-writer
description: 起草或重写论文的「引言 + 相关工作」，把研究背景、相关工作、研究空白、贡献四部分写成引用绑定论断、分组可比较、空白可推导、贡献对得上图表与结果的可核验稿件。当用户说「写引言」「改写 introduction」「整理相关工作」「related work 分组」「补引用」「核对贡献」「研究空白怎么讲」「reviewer 说引言没讲清楚」，或给出论文 PDF / 提纲 / 参考文献要求「写一段 introduction 并标注引用来源」时使用。也用于投稿前的引用覆盖、引用元数据、贡献-图表一致性自查。
---

# 引言与相关工作写作（引文锚定版）

## 快速开始（60 秒）

```bash
python3 resources/scripts/init_case.py --input /input --work /app/work --output /app/output
# 读 /app/work/00_input.md（受众/语言/格式）与 00_missing.md（缺什么）
# 按 §3.1→§3.5 生成五份结构文件：证据账本 / 文献卡 / 路线矩阵 / 空白链 / 贡献表
# 用 resources/templates/draft.template.md 填四节，写到 /app/output/draft.md
python3 resources/scripts/lint_writing.py --out /app/output --strict
python3 resources/scripts/build_result.py --out /app/output --case-id <case_id>
```

**预算提示**：一次完整流程约 8–15 次模型调用。先把骨架与证据账本写到磁盘（可随时续写），再逐节补全。
lint 是确定性脚本，不消耗模型请求，可以反复跑。

## 0. 这个 Skill 解决什么问题

基础模型写引言最常见的四种失败，本 Skill 逐条给出可执行的对抗手段：

| 失败 | 表现 | 本 Skill 的机制 |
|---|---|---|
| 空转铺垫 | "近年来，X 受到广泛关注" | 背景必须落到**具体未解决问题 + 技术约束**，否则 lint 报错（§4.1） |
| 逐篇罗列 | 一段一篇文献摘要 | 强制按**技术路线分组**，同一维度横向比较（§3.3） |
| 空白无据 | "目前尚无研究……" | 空白必须由**已引文献的共同限制**推导，且至少 2 条引用（§3.4） |
| 贡献对不上 | 贡献写了实验结果里没有的东西 | 每条贡献必须有 `C` 编号 + 图表/章节定位（§3.5） |

**核心原则：先建证据账本，再写句子；写作者与核对者分离。**
正文里的每个数字、每条对他人的转述、每条空白断言，都必须能回到 `evidence.jsonl` 里的一行。

## 1. 输入（先读文件，不要凭标签猜）

执行时通常存在：

- `/input/case.json` — 案例元数据（字段名可能是 `task`、`materials`、`audience`、`venue`、`language`、`citation_style`、`output_contract`；**按实际键名读，不要假设**）
- `/input/task.md` 或 `task.md` — 任务说明（体裁、篇幅、受众、语言、格式、必须覆盖的要素）
- 论文原文/草稿/提纲/参考文献表/实验记录，通常在 `/input/` 下（PDF、md、docx、bib、csv 等）

第一步永远是：

```bash
python3 resources/scripts/init_case.py --input /input --work /app/work
```

它会把 case.json 的键、task.md 的约束、材料清单（含每个 PDF 的可抽取文本长度）写进 `work/00_input.md`，
并把缺失项列成 `work/00_missing.md`。**不要跳过这一步直接写。**

若 `case.json` 缺 `case_id`，用 `init_case.py` 生成的哈希 id，并在 result.json 的 `uncertainty` 里注明。

## 2. 输出契约（全部落在 `/app/output/`）

| 文件 | 内容 | 必需 |
|---|---|---|
| `draft.md` | 四节正文：`## 研究背景` `## 相关工作` `## 研究空白` `## 贡献` | 是 |
| `evidence.jsonl` | 证据账本，一行一条（见 `resources/templates/evidence.schema.json`） | 是 |
| `citations.csv` | 文献卡：key、作者、年份、venue、标题、来源定位、转述、路线、局限、核验状态 | 是 |
| `related_work_matrix.md` | 路线 × 比较维度矩阵 + 分组理由 | 是 |
| `gap_chain.md` | 每条空白的推导链（引用集合 → 共同限制 → 缺口 → 本文对应） | 是 |
| `contributions.csv` | `C1..Cn` 与章节/图/表/数字/证据 id 的对齐 | 是 |
| `result.json` | 结构化结果（字段见 `resources/reference/result_schema.json`） | 是 |
| `change_log.md` | 改写差异、人工确认项、材料缺口 | 是 |

`result.json` 最小字段：

```json
{
  "case_id": "...",
  "status": "complete | partial | failed",
  "language": "zh | en",
  "artifacts": {"draft": "draft.md", "evidence": "evidence.jsonl", "citations": "citations.csv",
                 "matrix": "related_work_matrix.md", "gap_chain": "gap_chain.md", "contributions": "contributions.csv"},
  "sections": {"background": true, "related_work": true, "gap": true, "contributions": true},
  "citations": {"total": 0, "verified_from_source": 0, "unverified": 0, "missing_keys": []},
  "checks": {"uncited_comparisons": [], "untraced_numbers": [], "filler_hits": [],
              "gap_without_evidence": [], "contribution_without_locator": []},
  "human_review": [],
  "uncertainty": [],
  "limitations": [],
  "change_log": []
}
```

**先写 `draft.md` 的骨架 + `evidence.jsonl`，再润色。** 平台有请求数/时长预算，宁可交付"结构完整、证据可查"的 partial，也不要交付"文采好但引用对不上"的稿子。

## 3. 六步流程（每步都有验收条件）

### 3.1 建证据账本 `evidence.jsonl`

一行一个可核对单元，`id` 形如 `E1`、`E2`：

```json
{"id":"E1","type":"fact|number|claim|citation|figure|table|term","text":"材料原文片段（≤400字符）","source":"paper.pdf#p.3","quote":"逐字引文","confidence":"high|medium|low","note":""}
```

- `number` 类必须**逐字**记录原文写法（`0.87`、`87%`、`1.2e-3` 都算不同写法，保持可追溯）。
- 找不到出处的数字**不入账**，也就**不许**进正文。
- 验收：账本条数 ≥ 正文句子数的 1/3；每个 `number` 都有 `source` + `quote`。

### 3.2 文献卡 `citations.csv`

列：`key,authors,year,venue,title,source_locator,claim_one_line,route,data_eval,limitation,relation,verification`

- `verification` ∈ `verified_from_source`（材料里有原文可引）/ `from_bibliography`（只有题录信息）/ `unverified`（凭空出现，**禁止**）。
- 只允许引用材料中真实存在的文献。**不得编造作者、年份、DOI、页码。**
- 验收：`unverified = 0`；每条至少有 `authors`+`year`+`title` 或 `source_locator`。

### 3.3 路线分组矩阵 `related_work_matrix.md`

比较维度固定为五项：**问题设定 / 方法路线 / 数据与评价 / 优势 / 局限**。
按方法路线分组（不是按年份、不是按作者），每组 2–5 篇，组内同一维度横向对比，组间说明"为什么这样分"。

模板见 `resources/templates/related_work_matrix.md`。
验收：每条引用都出现在矩阵里；每组至少一个"局限"，且局限带引用 key。

### 3.4 空白推导链 `gap_chain.md`

每条空白写成四行：

```
G1: 已引工作 {C-a, C-b} 共同限制 = ...（证据 E7, E9）
    未覆盖场景/冲突结论 = ...
    本文对应 = ...（方法 §3 / 图 2 / 表 1）
    若无直接证据 → 标注「作者判断」
```

验收：每条 G 至少引用 2 条已有文献 key；"本文对应"必须指到具体章节/图表。

### 3.5 贡献对齐 `contributions.csv`

列：`cid,contribution_text,method_locator,result_locator,number,evidence_id,scope_limit`

- `C1..Cn`，每条都能在 `draft.md` 的 `## 贡献` 与正文里找到对照。
- `scope_limit` 写清适用边界（数据集/条件/规模），防止夸大。
- 验收：`method_locator` 或 `result_locator` 至少一个非空；含数字的贡献必须有 `evidence_id`。

### 3.6 写正文并跑 lint

```bash
python3 resources/scripts/lint_writing.py --out /app/output --strict
python3 resources/scripts/build_result.py --out /app/output --case-id <case_id>
```

`lint_writing.py` 返回非零即**必须修**；`--strict` 会把 warning 也当错误。
修完重跑，直到 `result.json` 的 `checks` 全空（或已在 `human_review` 里注明为何保留）。

## 4. 四道质量门（lint 会检查，评审也会看）

交付前逐条过一遍 `resources/checklists/quality_gate.md`（A–G 七组，约 5 分钟）。

### 4.1 立得住（背景）
- 背景段必须包含至少一个**具体未解决问题**和一项**技术约束**（数据稀缺、成本、尺度、精度、可解释性…）。
- 禁用空转句式（见 `resources/reference/phrasebook.md`）：
  "近年来受到广泛关注""随着…的快速发展""具有重要的理论意义和实际价值""引起了学者们的极大兴趣"。

### 4.2 分得清（相关工作）
- 一段只讲一条路线；组内比较必须落在同一维度（同为数据规模、同为评价方式…）。
- 转述他人工作时必须写清**结论 + 适用条件 + 局限**三者中的至少两项，禁止只写"某某提出了…"。

### 4.3 说得实（空白）
- 空白句必须由前文已引文献推出，句式例如：
  "上述工作均在 X 条件下验证（C-a, C-b），但都没有处理 Y；因此 Z 仍未被回答。"
- 作者判断（无文献支撑的推断）必须显式标注 `（作者判断）` / `(our assessment)`。

### 4.4 对得上（贡献与引用）
- 每条贡献 ↔ 方法/图/表/数字 一一对应。
- 引用元数据齐全（作者、年份、来源），格式统一。

## 5. 写作规则（句法层，直接照做）

1. 引用标记统一用 `[[C:key]]`，紧跟被支撑的论断；一个句子多个来源写 `[[C:a,b]]`。
2. 一句话只承担一个论断；对照句用"在…条件下 A 优于 B [[C:…]]"，不写"显著提升"这类无数字判断。
3. 时态：他人工作用过去时/现在完成时，本文贡献用现在时。
4. 每段 ≤ 6 句；段首句是论断不是铺垫。
5. 中英混排时术语首次出现给英文原文，之后统一。
6. 不写"首次""填补空白"等强断言，除非材料里有明确证据支撑。

**句式模板**：`resources/reference/argument_patterns.md` 给出四节各自可套用的句式（失效点切入、
同维度比较、共同限制推导、贡献定位与边界），每类含正例/反例。写作时先套模板再润色，
比从零起草更稳，也更容易通过 §4 的质量门。

## 6. 脚本

| 脚本 | 用途 | 依赖 |
|---|---|---|
| `resources/scripts/init_case.py` | 读输入、建 work 骨架、抽 PDF 文本、列缺失项 | Python 3.9+ 标准库 |
| `resources/scripts/lint_writing.py` | 结构/引用/数字/空转句/空白链检查 | 标准库 |
| `resources/scripts/build_result.py` | 汇总 lint 结果生成 `result.json` | 标准库 |

安装：无需安装，`python3 resources/scripts/<name>.py --help` 即可看到参数。

**若 `resources/` 未被一起安装**（只有 SKILL.md 可用）：不要停下，按 §3 的手工步骤执行，
用 §4 的四道质量门与 `resources/checklists/quality_gate.md` 的条目逐条自查，并在 `result.json` 的
`limitations` 中写明"lint 脚本不可用，检查为人工完成"。

## 7. 异常处理（必须显式反映在 `result.json`）

| 情况 | 处置 |
|---|---|
| 材料里没有 PDF/无参考文献表 | 只写材料能支撑的部分；`status=partial`；`limitations` 写明"文献库为空，相关工作仅基于给定材料" |
| 引用查不到原文 | `verification=from_bibliography`，正文引用保留但 `uncertainty` 标注"元数据未核验" |
| 材料互相冲突（同一指标两个值） | 两个值都入账，正文并列并注明出处，`human_review` 列出待确认项 |
| 目标期刊格式未知 | 用 `citation_style=unknown`，正文用 `[[C:key]]`，在 `limitations` 说明可后续批量替换 |
| 材料不足以推出空白 | 不硬写；标注"（作者判断）"或留 TODO，`status=partial` |
| 语言切换（要求英文） | 四节标题改 `## Background` `## Related Work` `## Research Gap` `## Contributions`，lint 自动识别中英标题 |

### 7.1 预算不够时的降级顺序

按重要性依次交付，每条都能独立成立、可被复核：

1. `draft.md` 四节骨架 + `evidence.jsonl`（数字与关键事实）——**最低可交付**
2. `citations.csv`（含 verification 状态）
3. `gap_chain.md`（每条 ≥2 引用）
4. `contributions.csv`（locator 齐全）
5. `related_work_matrix.md`（全量路线矩阵）
6. `result.json` + `change_log.md`

到第 3 步就超时，也要把 1–2 步写盘并把 `result.json.status` 设为 `partial`，不要留空文件。

## 8. 最小调用示例

输入 `/input/task.md`：「为我的论文写引言，主题是低资源场景下的 X 方法，受众是领域期刊审稿人，要求覆盖 8–12 篇相关工作。」

```bash
python3 resources/scripts/init_case.py --input /input --work /app/work
# 读 work/00_input.md → 建 /app/output/evidence.jsonl、citations.csv、related_work_matrix.md
# 写 draft.md 四节 → 跑 lint → 修 → build_result.py
```

示意输出（**示例，非真实结果**）见 `resources/examples/example_output.md`。

**完整示例**：`examples/worked_case/` 是一份可直接检查的完整产物（四节正文 + 证据账本 + 文献卡 +
路线矩阵 + 空白链 + 贡献表 + lint 报告 + result.json），主题为"面向 RAG 的逐论断引用"。
其中 8 篇相关工作为真实文献（`examples/worked_case/materials/refs.md` 附 arXiv 编号可核对），
"本文"的方法与数字为虚构，并在 `evidence.jsonl` 中以 `confidence=synthetic` 明确标注。
可运行 `python3 resources/scripts/lint_writing.py --out examples/worked_case --strict` 复核（应为 0 error）。

## 9. 限制

- 不做文献检索：只使用 `/input` 中提供的材料；需要新文献时明确告知用户提供。
- 不评估科学正确性，只保证"可核验"（来源、绑定、对齐）。
- 引用格式只做 `[[C:key]]` 统一标记，投稿前需按目标期刊样式批量转换。
- 字数/篇幅按 task.md；未指定时：背景 1 段、相关工作 3–4 段、空白 1 段、贡献 3–5 条。
