# G-P2F-PROOF 门禁再评估

**门禁状态：`G-P2F-PROOF = NOT PASS`；`recommend_pass = false`；`G2_authorized = false`。**

## 14 项门禁逐项状态（沿用 T4/T5 口径，T6 仅更新研究证据）

| # | 门禁项 | 状态 | T6 依据 |
|---|---|---|---|
| 1 | 18/18 数学证明 | NOT PASS | CLAV 闭环；TORSO/HEAD PARTIAL、HAND CONDITIONAL；未达 18/18 |
| 2 | 六个复杂部件 | NOT PASS | 6/7/16/17 未闭环 |
| 3 | 144 项软件证书义务 | NOT PROVEN | 216 矩阵 L4=0、L5=0 不变 |
| 4 | 严格 iff | NOT PASS | 研究层 CLAV 严格 iff 闭环；生产未实现、TORSO/HEAD/HAND 未闭环 |
| 5 | 精确等号 | NOT PROVEN | CLAV 精确等号已证；18 部件软件判定未闭合 |
| 6 | 根隔离与候选完整性 | NOT PASS | CLAV 6 候选闭环；TORSO/HEAD/HAND 候选算法未闭环 |
| 7 | binary64 与超越函数 | NOT PROVEN | HAND 冲突最小复现已证；无全域误差传播证明，路径 B 待裁 |
| 8 | 研究证据真实性 | NOT PASS | T6 固定点审计通过、撤回记录保留；上游未清零项不变 |
| 9 | 正式测试 | NOT RUN | 未授权 G2 |
| 10 | 基线完整性 | PASS | T5 166/166 零漂移；T4 已知 1 项记录不修改 |
| 11 | 规则版本一致性 | BLOCKED | G1 未签批、D-20 未下达 |
| 12 | 生产接口一致性 | BLOCKED | 3 精确接口未实现 |
| 13 | 变更授权 | BLOCKED | 未签批 |
| 14 | 未解决问题 | NOT PASS | 见 `UNRESOLVED-PROOF-GAPS.md` |

## 强制列出项

- 18 部件精确数学证明状态：14 PROVEN / 2 PARTIAL / 2 CONDITIONAL（研究层）；组合整体 PARTIAL。
- 216 项义务状态：L1 216 / L2 60 / L3 216 / L4 0 / L5 0。
- 12 类软件证书义务状态：研究准备存在，L4/L5 全部未完成（0/216）。
- 生产接口实现状态：3 个精确接口 `NOT-IMPLEMENTED`（未授权）。
- 正式测试状态：`NOT-RUN`。
- `G-P2F-PROOF`：`NOT PASS`。
- G2 授权状态：`false`（未授权）。

即使四个数学缺口部分/全部推进，也不得自动宣布门禁 PASS；须 GPT 独立审查、Owner 最终决定。
