# Q12-P2.1 T6 · 四项核心证明缺口攻坚与跨部件精确性交付

- **任务编号**：`Q12-P2.1-T6-FOUR-PROOF-GAPS-CLOSURE-AND-EXACTNESS-READINESS-07`
- **性质**：P2-1 核心数学证明缺口闭环攻坚、精确算法完备性研究、跨部件严格语义核验（研究环境；不进入 G2）
- **输入基线**：T5 固定交付 168 文件 / 1,376,043 字节 / 聚合 SHA-256 `71f1f91190fb13d0ce5cc331aba206f48e533d4e01a38ced546ff12f02ad69e0`；T4 冻结输入 364 文件 / 13,889,365 字节 / `2cf122d1845f80492ddaa031c4552db7d5576cbd3b46a0fde27636380ec5262d`。T6 复核：T5 目录 `20-SHA256SUMS.txt` 166/166 零漂移，T4 快照唯一已知失配 `T5-FROZEN-01` 记录不修改。
- **门禁结论**：`G-P2F-PROOF = NOT PASS`，`recommend_pass = false`，`G2_authorized = false`。

## 一、四项缺口最终状态（严格标记）

| 缺口 | 对象 | T6 状态 | 已证内容 | 未闭环内容 |
|---|---|---|---|---|
| `UG-TORSO-01` | TORSO_SHELL(6)/TORSO_INNER(7) | **PARTIAL** | 统一半代数描述；23/13 光滑面片普查；KKT 法锥结构完备性；Bezout 上界 11,174,400；15/15 案例分层覆盖；L1–L7 单点适用域 | 可执行全域精确枚举算法、有限终止实现与候选最小值等价 **NOT-PROVEN** |
| `UG-HEAD-01` | HEAD(1) | **PARTIAL** | 全参数族 `(pu,pv,py_off)∈R³` 次数恒 36/6，首项系数参数无关非零（486 精确节点插值）；RCF 可判定性 | 显式符号 Sturm QF 布尔条件 `UG-HEAD-01-REMAIN` **NOT-PROVEN** |
| `UG-CLAV-01` | CLAV(3) | **PROVEN（研究层）** | 并集投影定理；Γ 6 个闭式候选；遮挡剔除正确性；精确等号 `d²∈Q(√Q)`；平面二次曲线 KKT+Sturm 精确决策；14 组测试 + 272 点独立多根式网格零违例；有限终止 | L4 正式测试 / L5 生产证书 `NOT-RUN` |
| `UG-HAND-01` | HAND_L(16)/HAND_R(17) | **CONDITIONAL / PARTIAL** | 掌心超越域 `K=Q(c)`（Lindemann-Weierstrass）；左右手分别审计；20/20 胶囊非凸精确见证；镜像等距显式验证；路径 B binary64 语义冲突最小复现 | palm-胶囊交线全域 Sturm 完备性、路径 B 候选完备性 **NOT-PROVEN**；路径 B 维持 `CONDITIONAL` |

18 部件研究层：14 `PROVEN` / 2 `PARTIAL`（6,7）/ 2 `CONDITIONAL`（16,17）；组合精确性整体 **PARTIAL**（不得由单部件推断整体）。216 项义务 L1=216 / L2=60 / L3=216 / L4=0 / L5=0，**未提升任何 L4/L5**。

## 二、必须交付的 17 份文件

1. `README.md`（本文件）
2. `TORSO-GLOBAL-CANDIDATE-COMPLETENESS-PROOF.md`
3. `HEAD-FULL-PARAMETER-FAMILY-PROOF.md`
4. `CLAV-GAMMA-EXACT-CANDIDATE-PROOF.md`
5. `HAND-LR-PALM-TRANSCENDENTAL-PROOF.md`
6. `18-PART-CROSS-EXACTNESS-AUDIT.md`
7. `UNIFIED-EXACT-ALGORITHM-SPECIFICATION.md`
8. `PROOF-OBLIGATION-MATRIX-216.json`
9. `COUNTEREXAMPLE-AND-DEGENERACY-MATRIX.json`
10. `PROOF-CERTIFICATE-INDEX.json`
11. `INDEPENDENT-REPRODUCTION-REPORT.md`
12. `EXECUTION-AND-FAILURE-LOG.md`
13. `OWNER-DECISION-AND-AUTHORIZATION-BOUNDARY.md`
14. `UNRESOLVED-PROOF-GAPS.md`
15. `G-P2F-PROOF-GATE-REASSESSMENT.md`
16. `manifest.json`
17. `SHA256SUMS.txt`

## 三、支撑材料

- `01-frozen-baseline/`：T5/T4 只读基线复核与只读快照验证；
- `11-research-scripts-and-oracles/`：全部 T6 程序（9 个研究脚本 + 隔离运行器 + 固定输入 JSON）；
- `12-execution-logs/`：全部 35 次运行的 `meta.json`、结果、stdout/stderr 与 `EXECUTION-SUMMARY.json`（含失败迭代与撤回运行）；
- `14-automated-consistency-audit.py/.json`：固定点一致性审计（不含自指哈希）；
- `text-mirror/`：全部 `.md/.json/.py/.txt` 的逐字节 `.txt` 镜像。

## 四、复现

见 `INDEPENDENT-REPRODUCTION-REPORT.md`。所有脚本以 `python -X utf8 -I` 经隔离运行器执行，输入 SHA 前后双核验，非零退出即失败。最终 9 个运行 `exit_code=0` 且 `result.json.all_ok=true`。

## 五、权限边界

本轮仅授权研究环境中的数学研究、证明构造、研究算法、参考验证与证据整理。**不授权** G2、Phase 2/3/5、生产内核、`regions.js` 等生产模块、Schema、校验器、正式样例、基线或冻结包修改、S1.6。所有 Owner 既有裁定保持不变。
