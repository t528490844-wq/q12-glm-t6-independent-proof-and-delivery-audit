# 执行与失败日志

- 运行总数：**34**；最终成功 **9**；失败迭代 **24**；撤回运行 1（`T6_clav_boundary_theorem_v2`）。
- 全部 `meta.json`、结果、stdout/stderr 见 `12-execution-logs/`；汇总 `12-execution-logs/EXECUTION-SUMMARY.json`。

| 运行 ID | exit | 耗时(s) | result.all_ok | 状态 | 末行日志/原因 |
|---|---|---|---|---|---|
| `T6_clav_boundary_theorem_v1` | 1 | 0.09 | None | FAILED_ITERATION | ModuleNotFoundError: No module named 't6_clav_conic_solver' |
| `T6_clav_boundary_theorem_v2` | 0 | 0.09 | True | RETRACTED_SUPERSEDED_BY_v6 | {"all_ok": true, "g": "-42359/1000000", "min_nL_dR": "1228411/8161125000"} |
| `T6_clav_boundary_theorem_v3` | 1 | 0.11 | None | FAILED_ITERATION | AssertionError |
| `T6_clav_boundary_theorem_v4` | 1 | 0.11 | None | FAILED_ITERATION | AssertionError |
| `T6_clav_boundary_theorem_v5` | 1 | 0.12 | None | FAILED_ITERATION | AttributeError: module 't6_clav_exact' has no attribute 'cross' |
| `T6_clav_boundary_theorem_v6` | 0 | 0.10 | True | FINAL_OK | {"all_ok": true, "g": "-42359/1000000", "analytic_lb": "42359/272037500", "witness_transversal": true} |
| `T6_clav_conic_solver_v1` | 1 | 0.11 | None | FAILED_ITERATION | TypeError: argument should be a string or a Rational instance |
| `T6_clav_conic_solver_v2` | 0 | 0.21 | True | FINAL_OK | {"all_ok": true, "decisions": [["S_R_cap_S_L_comp1", "CERTIFIED", 4, 2, false], ["S_R_cap_S_L_comp2", "CERTIFI |
| `T6_clav_conic_v1` | 0 | 0.12 | True | FINAL_OK | {"all_ok": true, "C0": "-232/65293", "strata_classes": 13} |
| `T6_clav_exact_v1` | 1 | 0.09 | None | FAILED_ITERATION | TypeError: unsupported operand type(s) for /: 'QE' and 'Fraction' |
| `T6_clav_exact_v2` | 0 | 0.11 | True | FAILED_ITERATION | {"all_ok": true, "tests": 11, "occluded_candidates": 22} |
| `T6_clav_exact_v3` | 0 | 0.10 | True | FINAL_OK | {"all_ok": true, "tests": 11, "occluded_candidates": 16} |
| `T6_clav_gamma_complete_v1` | 1 | 0.10 | None | FAILED_ITERATION | AttributeError: module 't6_clav_exact' has no attribute 'cross' |
| `T6_clav_gamma_complete_v10` | 1 | 2.13 | False | FAILED_ITERATION | {"all_ok": false, "tests": 14, "grid_points": 272, "cross_check": true, "occlusion": true, "grid_ok": false, " |
| `T6_clav_gamma_complete_v11` | 0 | 2.15 | True | FINAL_OK | {"all_ok": true, "tests": 14, "grid_points": 272, "cross_check": true, "occlusion": true, "grid_ok": true, "un |
| `T6_clav_gamma_complete_v2` | 1 | 0.40 | False | FAILED_ITERATION | {"all_ok": false, "tests": 14, "grid_points": 408, "cross_check": true, "occlusion": false, "grid_ok": false} |
| `T6_clav_gamma_complete_v3` | 1 | 0.10 | None | FAILED_ITERATION | NameError: name 'win' is not defined. Did you mean: 'bin'? |
| `T6_clav_gamma_complete_v4` | 1 | 0.31 | False | FAILED_ITERATION | {"all_ok": false, "tests": 14, "grid_points": 272, "cross_check": true, "occlusion": true, "grid_ok": false} |
| `T6_clav_gamma_complete_v5` | 1 | 0.10 | None | FAILED_ITERATION | AssertionError |
| `T6_clav_gamma_complete_v6` | 1 | 0.10 | None | FAILED_ITERATION | NameError: name 'qe_rational_bounds' is not defined |
| `T6_clav_gamma_complete_v7` | 1 | 0.44 | False | FAILED_ITERATION | {"all_ok": false, "tests": 14, "grid_points": 272, "cross_check": true, "occlusion": true, "grid_ok": false, " |
| `T6_clav_gamma_complete_v8` | 1 | 0.60 | False | FAILED_ITERATION | {"all_ok": false, "tests": 14, "grid_points": 272, "cross_check": true, "occlusion": true, "grid_ok": false, " |
| `T6_clav_gamma_complete_v9` | 1 | 2.41 | False | FAILED_ITERATION | {"all_ok": false, "tests": 14, "grid_points": 272, "cross_check": true, "occlusion": true, "grid_ok": false, " |
| `T6_cross_18_v1` | 1 | 0.65 | False | FAILED_ITERATION | {"all_ok": false, "witnesses_14_12": 15, "junctions": 11, "status_counts": {"PROVEN": 14, "PARTIAL": 2, "CONDI |
| `T6_cross_18_v2` | 0 | 0.12 | True | FINAL_OK | {"all_ok": true, "witnesses_14_12": 15, "junctions": 11, "status_counts": {"PROVEN": 14, "PARTIAL": 2, "CONDIT |
| `T6_hand_lr_exact_v1` | 1 | 0.09 | None | FAILED_ITERATION | AssertionError |
| `T6_hand_lr_exact_v2` | 1 | 0.10 | None | FAILED_ITERATION | AssertionError |
| `T6_hand_lr_exact_v3` | 1 | 0.12 | None | FAILED_ITERATION | AssertionError |
| `T6_hand_lr_exact_v4` | 1 | 0.09 | None | FAILED_ITERATION | TypeError: unsupported operand type(s) for /: 'IV' and 'Fraction' |
| `T6_hand_lr_exact_v5` | 1 | 0.09 | None | FAILED_ITERATION | AttributeError: 'float' object has no attribute 'numerator' |
| `T6_hand_lr_exact_v6` | 0 | 0.09 | True | FINAL_OK | {"all_ok": true, "mirror": true, "conflict_L": true, "conflict_R": true, "delta64": "56437094652196033/1298074 |
| `T6_head_full_v1` | 0 | 14.00 | True | FINAL_OK | {"all_ok": true, "I": ["24552223374152018104523564253184/867361737988403547205962240695953369140625", {}], "II |
| `T6_torso_global_v1` | 1 | 0.08 | False | FAILED_ITERATION | {"all_ok": false, "knots_ok": true, "stratum_counts": {"Omega_6_2D_smooth_pieces": 23, "Omega_7_2D_smooth_piec |
| `T6_torso_global_v2` | 0 | 0.09 | True | FINAL_OK | {"all_ok": true, "knots_ok": true, "stratum_counts": {"Omega_6_2D_smooth_pieces": 23, "Omega_7_2D_smooth_piece |

## 关键失败与修复记录

1. `T6_clav_boundary_theorem_v1`：缺依赖 `t6_clav_conic_solver` → 加 `--lib-files`。
2. `T6_clav_boundary_theorem_v2`：**错误声明** `S_R∩S_L⊂I₀` 曾通过脚本断言；随后语义复核发现 `x=0` 上横截交点，声明撤回，v3–v6 重建法锥引理与横截见证。
3. `T6_clav_boundary_theorem_v3/v4`：见证二次方程符号/参数写错 → 核对 `ed=DR[1]=-107/1000` 后修正。
4. `T6_clav_boundary_theorem_v5`：`t6_clav_exact.cross` 不存在 → 用 `CE.cross3`。
5. `T6_clav_conic_solver_v1`：`t4_poly` 期望 `Fraction` 而非 `Poly` → 改 `[F(...), ...]`。
6. `T6_clav_exact_v1`：`QE` 缺除法 → 补 `__truediv__/__rtruediv__/__pow__`。
7. `T6_clav_gamma_complete_v1–v10`：缺 `cross`、遮挡逻辑、网格点浮点截断、`Alg` 乘法归一化、侧向极小点公式多乘 `dr` 等逐步修复；v10 暴露侧向公式错误后同时修正 `t6_clav_exact.py`（v3 重跑通过）；v11 全通过。
8. `T6_hand_lr_exact_v1–v5`：胶囊非凸见证搜索、`IV` 除法、float/Fraction 混用等修复；v6 通过。
9. `T6_torso_global_v1`：15 案例覆盖检查错误要求查询 y 必在 R 段 → 改为分层覆盖理由，v2 通过。
10. `T6_cross_18_v1`：`ARM` 常量缺失、frustumFlat 参数数目、接缝种子点错误（(1,3) 实际不重叠）→ v2 通过。

## 说明

失败迭代与撤回运行全部保留在 `12-execution-logs/`，未删除、未改写；研究失败不视为用户授权或裁定。
