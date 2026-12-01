# 本文材料（虚构，仅用于示例）

## 摘要

检索增强生成把外部证据引入生成过程，但生成文本与所检索证据之间缺少逐条对应关系：
读者无法判断句子中的哪一部分由哪个片段支撑。本文提出 claim-level attribution 流程：
（i）把答案拆成原子论断；（ii）对每个论断重排并选取支撑片段；
（iii）用归因校验器判定 support / partial / unsupported。

## 结果（虚构）

在三个开放域问答数据集上，attribution precision 由 0.62 提升到 0.81，
unsupported claim rate 由 0.34 降到 0.19；端到端答案 F1 下降 0.8 个点。

## 方法要点（虚构）

- §3.1 论断拆分（claim decomposition）
- §3.2 证据重排（evidence re-ranking）
- §3.3 归因校验（attribution verifier）
- 图 2：流程总览；表 1：主结果；图 3：错误类型分布
