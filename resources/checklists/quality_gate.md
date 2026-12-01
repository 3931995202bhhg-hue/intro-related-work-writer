# 交付前质量门（逐条打勾，5 分钟）

对 `/app/output/` 逐项检查。任一项打叉，必须在 `result.json` 的 `human_review` 或 `limitations` 中说明原因。

## A. 结构完整

- [ ] `draft.md` 有且仅有四节：研究背景 / 相关工作 / 研究空白 / 贡献（英文：Background / Related Work / Research Gap / Contributions）
- [ ] 四节之间承接：背景末尾引出问题 → 相关工作按路线作答 → 空白由路线局限推出 → 贡献回应空白
- [ ] `evidence.jsonl`、`citations.csv`、`related_work_matrix.md`、`gap_chain.md`、`contributions.csv` 均存在且非空
- [ ] `result.json` 含 `case_id`、`status`、`artifacts`、`sections`、`citations`、`checks`、`human_review`、`uncertainty`、`limitations`、`change_log`

## B. 立得住（背景）

- [ ] 背景段有至少一个**具体未解决问题**（不是"仍有挑战"）
- [ ] 至少一项**技术约束**被量化（数据量 / 误差 / 成本 / 时延）
- [ ] 没有空转句：受广泛关注、随着…快速发展、具有重要意义、众所周知
- [ ] 背景里每个数字都能在 `evidence.jsonl` 找到

## C. 分得清（相关工作）

- [ ] 至少 2 条路线，每条 2–5 篇
- [ ] 同一路线内，比较落在同一维度（数据规模 / 评价口径 / 监督信号）
- [ ] 每条被引工作至少写了"结论 + 条件/局限"两项，而不是"某某提出了…"
- [ ] 每条引用都出现在路线矩阵里
- [ ] 矩阵写了分组理由，且指出未覆盖的路线

## D. 说得实（空白）

- [ ] 每条 G 至少引用 2 条已有文献
- [ ] 每条 G 写明"未覆盖场景/冲突结论"
- [ ] 每条 G 写明"本文对应 = 方法 §__ / 图 __ / 表 __"
- [ ] 没有文献支撑的推断已标注"（作者判断）"
- [ ] 没有"首次""填补空白"这类无证据强断言

## E. 对得上（贡献与引用）

- [ ] 每条贡献有 `method_locator` 或 `result_locator`
- [ ] 含数字的贡献有 `evidence_id`
- [ ] 贡献的 `scope_limit` 写明适用边界
- [ ] 引用元数据齐全（作者 / 年份 / 来源），格式统一
- [ ] `verification` 没有 `unverified`

## F. 机器检查

- [ ] `lint_writing.py --strict` 退出码为 0
- [ ] `lint_report.json` 的 `errors` 与 `warnings` 为空
- [ ] `build_result.py` 生成的 `result.json` 中 `sections` 全为 true

## G. 边界与诚实

- [ ] `status` 与实际相符（材料不足时必须是 `partial`）
- [ ] `uncertainty` 写明未核验的引用条数
- [ ] `limitations` 写明"未做文献检索""未评估科学正确性"
- [ ] `change_log.md` 记录了改写轮次与人工确认项
