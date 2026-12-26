# 15 · 研究脚本独立复现日志

- **复现环境**：Windows，Python 3.13.14，`python -X utf8 -I`（隔离模式，无用户 site-packages）；工作目录 `audit-repro/`（独立于 T6 快照，只读副本）
- **复现脚本**：`audit-scripts/audit_05_repro.py`
- **复现产物**：`audit-runs/repro-log.json`、`audit-runs/repro/<运行ID>/`（result.json、stdout、stderr）
- **结论：6/9 可原样（最小补丁）复现且结果与发布逐字段一致（A）；3/9 因公开快照缺 `t4_poly` 与 T4 冻结日志无法原样复现（B/受限）**

## 1. 复现方法

1. 将公开快照 `11-research-scripts-and-oracles/` 中 9 个脚本与 4 个输入 JSON、`isolation_runner.py` 复制到 `audit-repro/`。
2. 对 6 个**不依赖** `t4_poly`/T4 冻结日志的脚本做最小补丁：仅把 `sha(Q12/regions.js)`、`sha(Q12/ruleVersion.js)`、`sha(T4F/.../torso_knot_tie_exact.py)` 等外部文件哈希读取替换为占位符 `NOT_AVAILABLE_IN_T6_PUBLIC_SNAPSHOT`，**计算逻辑零改动**（`patched_script_sha256` 与快照脚本 SHA 不同，补丁点可审计）。
3. 以 `python -X utf8 -I <script>` 在 `audit-repro/` 下运行，保存 stdout/stderr/退出码/结果 JSON；比较结果时剔除 `frozen_inputs_sha256` 字段（因外部文件不可得）。

## 2. 复现结果

| 脚本 | 对应发布运行 | 退出码 | 结果与发布比较 | 结论 |
|---|---|---|---|---|
| `t6_torso_global.py` | `T6_torso_global_v2` | 0 | 逐字段相等（`diff_keys=[]`，仅外部哈希字段） | 复现成功 |
| `t6_clav_exact.py` | `T6_clav_exact_v3` | 0 | 逐字段相等 | 复现成功 |
| `t6_clav_conic_decomposition.py` | `T6_clav_conic_v1` | 0 | 逐字段相等 | 复现成功 |
| `t6_clav_gamma_complete.py` | `T6_clav_gamma_complete_v11` | 0 | 逐字段相等（14 测试 + 272 网格点全一致） | 复现成功 |
| `t6_hand_lr_exact.py` | `T6_hand_lr_exact_v6` | 0 | 逐字段相等（含 20/20 非凸见证、冲突见证、delta64） | 复现成功 |
| `t6_cross_18_parts.py` | `T6_cross_18_v2` | 0 | 逐字段相等（含 15 重叠见证、11 接缝、14/2/2 错误汇总） | 复现成功 |
| `t6_head_full_family.py` | `T6_head_full_v1` | — | 无法运行 | **阻塞**：`import t4_poly` 缺失；读取 T4 冻结 `out-result.json` 缺失 |
| `t6_clav_conic_solver.py` | `T6_clav_conic_solver_v2` | — | 无法运行 | **阻塞**：`import t4_poly` 缺失 |
| `t6_clav_boundary_theorem.py` | `T6_clav_boundary_theorem_v6` | — | 无法运行 | **阻塞**：`import t6_clav_conic_solver → t4_poly` 缺失 |

- `reproduced_count=6, attempted_count=6, blocked_count=3, all_ok=true`。
- 6 个成功复现脚本的 stdout 与发布运行日志逐字节一致；结果 JSON 在剔除外部哈希字段后与发布结果**完全相等**。
- 复现再次确认 `t6_cross_18_parts.py` 会产出 `status_counts = {PROVEN:14, PARTIAL:2, CONDITIONAL:2}`——说明 14/2/2 是脚本硬编码的稳定输出（错误可复现，见 09 报告）。

## 3. 阻塞原因与影响评估

- **根因**：T6 公开快照未包含 `t4_poly.py`（T4 研究脚本库）与 T4 冻结日志 `T4_head_symbolic_recompute_v1/out-result.json`、`T4_head_deepen_v6/out-result.json`，而 3 个脚本直接 import/读取它们。属公开交付包**自包含性缺口**，不是 T6 运行真实性问题（9 个运行的 meta 已记录脚本与输入哈希，运行日志完整）。
- **影响**：
  - HEAD 的 36/6 与 LC 常数性：已由审计独立从零实现复核（见 05 报告，A 级），不依赖原脚本重跑；
  - `T6_clav_conic_solver_v2`（conic Sturm 交叉核验，非并集 SDF 必需）与 `T6_clav_boundary_theorem_v6`（撤回定理 + 法锥引理）：未能原样重跑，但撤回内容、法锥下界与横截见证已独立核验（见 06 报告）；
  - 结论不因此改变，但"公开快照内 9/9 脚本可独立复现"不成立，只能确认 6/9。

## 4. 结论

- 6/9 研究脚本可独立复现且结果与发布完全一致（A 级）。
- 3/9 脚本因公开快照缺 `t4_poly` 与 T4 冻结日志无法原样复现（B 级受限）；需在后续交付中补齐依赖或提供自包含副本。
