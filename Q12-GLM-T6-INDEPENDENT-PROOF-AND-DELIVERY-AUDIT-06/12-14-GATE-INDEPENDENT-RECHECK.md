# 12 · 14 项门禁独立复核

- **审计对象**：`G-P2F-PROOF-GATE-REASSESSMENT.md`（SHA `562b8c5c…`）、`UNRESOLVED-PROOF-GAPS.md`、`OWNER-DECISION-AND-AUTHORIZATION-BOUNDARY.md`、`PROOF-OBLIGATION-MATRIX-216.json`、18 部件/四项证明文档、运行日志
- **审计依据**：`audit-runs/integrity-summary.json`、`matrix-recheck.json`、`18part-recount.json`、`runlog-audit.json`、`baseline-audit.json`、`math-checks.json`、`cross18-independent.json`
- **独立结论：`G-P2F-PROOF = NOT PASS`，`recommend_pass = false`，`G2_authorized = false`（证据等级 A）**

## 14 项逐项独立复核

| # | 门禁项 | T6 状态 | 独立复核状态 | 独立依据 | 等级 |
|---|---|---|---|---|---|
| 1 | 18/18 数学证明 | NOT PASS | **NOT PASS** | 逐行正确计数 13 PROVEN / 3 PARTIAL（1,6,7）/ 2 CONDITIONAL（16,17）；即使按 T6 错误汇总 14 也远未达 18/18 | A |
| 2 | 六个复杂部件 | NOT PASS | **NOT PASS** | 六复杂部件（1,3,6,7,16,17）仅 CLAV(3) 研究层闭环；HEAD(1) PARTIAL、TORSO(6,7) PARTIAL、HAND(16,17) CONDITIONAL；5/6 未闭环 | A |
| 3 | 144 项软件证书义务 | NOT PROVEN | **NOT PROVEN** | 216 矩阵独立重算 L4=0、L5=0（216/216 `formal_software_certificate_status=NOT-PROVEN`，`formal_test_status=NOT-RUN`） | A |
| 4 | 严格 iff | NOT PASS | **NOT PASS** | 仅 CLAV 研究层严格 iff 闭环；生产未实现（3 精确接口 NOT-IMPLEMENTED）；TORSO/HEAD/HAND 未闭环 | A |
| 5 | 精确等号 | NOT PROVEN | **NOT PROVEN** | CLAV 精确等号（`Q(√Q)` 精确 sign）已证并独立复现；其余部件软件级精确判定未闭合，L4/L5=0 | A |
| 6 | 根隔离与候选完整性 | NOT PASS | **NOT PASS** | 仅 CLAV 6 闭式候选闭环（独立 14/14 复现）；TORSO 可执行枚举未实现、HEAD 符号 Sturm 未证、HAND 超越域 Sturm 未完成 | A |
| 7 | binary64 与超越函数 | NOT PROVEN | **NOT PROVEN** | HAND 语义冲突最小复现独立确认（`delta64≠0`，见证点 exact in / binary64 out）；无全域误差传播证明；路径 B CONDITIONAL 待 Owner 裁定 | A |
| 8 | 研究证据真实性 | NOT PASS | **NOT PASS** | 固定点审计 110/110 通过、撤回记录保留（v2 保留、状态 RETRACTED）；但独立发现 README 第 43 行"35 次运行"与实际 34 次不符、18 部件汇总 14/2/2 与逐行 13/3/2 不符（真实统计错误）；上游未清零项不变 | A（结论）/E（缺陷证据） |
| 9 | 正式测试 | NOT RUN | **NOT RUN** | 34 次运行全部为研究脚本隔离运行；无 G2/正式测试证据；`OWNER-DECISION-AND-AUTHORIZATION-BOUNDARY.md` §1 明确不进入 G2 | A |
| 10 | 基线完整性 | PASS | **PASS** | 独立核验：T5 168 文件 / 1,376,043 字节 / 聚合 SHA `71f1f911…` 一致，166/166 行零漂移；T4 364 文件 / 13,889,365 字节 / 聚合 SHA `2cf122d1…` 一致，363 行中唯一失配 `14-automated-consistency-audit.json` 为已知 `T5-FROZEN-01` 且未修改 | A |
| 11 | 规则版本一致性 | BLOCKED | **BLOCKED** | G1 未签批、D-20 未下达（`OWNER-DECISION-AND-AUTHORIZATION-BOUNDARY.md` §1、§2.3）；未修改 `ruleVersion.js`/Schema/校验器 | A |
| 12 | 生产接口一致性 | BLOCKED | **BLOCKED** | 3 个精确接口 `NOT-IMPLEMENTED`（未授权；`UNRESOLVED-PROOF-GAPS.md` `L4-L5` 行）；未访问/修改生产代码 | A |
| 13 | 变更授权 | BLOCKED | **BLOCKED** | 无 Owner 书面实施授权；T6 仅研究环境授权 | A |
| 14 | 未解决问题 | NOT PASS | **NOT PASS** | `UNRESOLVED-PROOF-GAPS.md` 列出 `UG-TORSO-01-REMAIN`、`UG-HEAD-01-REMAIN`、`UG-HAND-01-REMAIN`、`UG-HAND-PATHB`、`UG-CROSS-01`、`L4-L5` 全部未清零 | A |

## 强制列出项独立核对

| 项 | T6 声明 | 独立核对 |
|---|---|---|
| 18 部件精确数学证明状态 | 14 PROVEN / 2 PARTIAL / 2 CONDITIONAL | **错误**；逐行正确为 13 / 3（1,6,7）/ 2（16,17）——见 09 报告 |
| 216 项义务状态 | L1 216 / L2 60 / L3 216 / L4 0 / L5 0 | 独立重算完全一致 |
| 12 类软件证书义务 | 研究准备存在，L4/L5 0/216 | 独立核对 216 行全为 `NOT-PROVEN` / `NOT-RUN`；12 类 × 18 部件 = 216 均匀分布 |
| 生产接口实现状态 | 3 个精确接口 NOT-IMPLEMENTED | 与未解决文档一致；无实现证据 |
| 正式测试状态 | NOT-RUN | 无正式测试运行证据 |
| `G-P2F-PROOF` | NOT PASS | 独立确认 NOT PASS |
| G2 授权状态 | false | 独立确认 false |

## 结论

- 14 项门禁独立复核结果与 T6 逐项一致（1–14 状态全部相同）。
- `G-P2F-PROOF = NOT PASS`、`recommend_pass = false`、`G2_authorized = false` 独立确认成立。
- 门禁 8 的"研究证据真实性"存在两项已证文档缺陷（README 35 vs 34、18 部件汇总 14/2/2 vs 13/3/2），均不改变 NOT PASS 结论，但须在后续引用前更正。
