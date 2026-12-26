# 14 · 35 次运行声明与最终 9 次运行真实性独立复核

- **审计对象**：`README.md`、`EXECUTION-AND-FAILURE-LOG.md`、`12-execution-logs/`（34 个运行目录）、`EXECUTION-SUMMARY.json`、各运行 `meta.json` / `out__result.json` / `logs__stdout.log` / `logs__stderr.log`
- **审计脚本**：`audit-scripts/audit_04_runs.py`
- **审计输出**：`13-35-RUN-LOG-INTEGRITY-AUDIT.csv`（34 行）、`audit-runs/runlog-audit.json`
- **独立结论：运行证据本身 PASS（A）；"35 次"声明为真实文档错误（E）；最终 9 次运行真实性 PASS（A）**

## 1. "35 次运行"与实际 34 次

| 来源 | 运行数 |
|---|---|
| `README.md` 第 43 行 | **"全部 35 次运行"** |
| `EXECUTION-AND-FAILURE-LOG.md` 第 3 行 | 34（"运行总数：34；最终成功 9；失败迭代 24；撤回运行 1"） |
| `12-execution-logs/EXECUTION-SUMMARY.json` | `run_count = 34`、`len(runs) = 34` |
| `12-execution-logs/` 实际运行目录 | **34 个** |
| 独立审计脚本 `audit_04_runs.py` | **34 个目录，34 条记录，全部一致** |

**判定**：README 第 43 行"35 次"是**真实文档错误（E 级）**。34 次运行完整构成：`FAILED_ITERATION 24` + `FINAL_OK 9` + `RETRACTED_SUPERSEDED_BY_v6 1`（`T6_clav_boundary_theorem_v2`）= 34，无缺失、无多余目录。EXECUTION-SUMMARY 与 EXECUTION-AND-FAILURE-LOG 均正确写 34，仅 README 写 35；不存在"少记录了 1 次运行"的证据。

## 2. 34 次运行记录一致性

- 每个运行目录均含 `meta.json`、`logs__stdout.log`、`logs__stderr.log`；有结果的运行含 `out__result.json`。
- 独立核对 `meta.json` 的退出码 / `all_ok` 与 `EXECUTION-SUMMARY.json` 逐条一致：`inconsistent_runs = []`。
- 状态分布：`FAILED_ITERATION 24`（其中 23 个为非零退出/异常或 `all_ok=false`，1 个为 `T6_clav_exact_v2`：exit 0、`all_ok=true` 但被 v3 替代的旧迭代）、`FINAL_OK 9`、`RETRACTED 1`。
- 两个 `exit_code=0` 但非 FINAL_OK 的运行已核查：
  - `T6_clav_boundary_theorem_v2`：`exit 0`、`result.all_ok=true`，但声明错误已撤回（`RETRACTED_SUPERSEDED_BY_v6`），日志保留；
  - `T6_clav_exact_v2`：`exit 0`、`result.all_ok=true`，`status=FAILED_ITERATION`（被 v3 替代的旧迭代，`occluded_candidates=22` → v3 为 16）；属正常迭代记录，不构成矛盾。
- 失败迭代与撤回运行均保留在 `12-execution-logs/`，未删除、未改写（与文档声明一致）。

## 3. 最终 9 次运行真实性（独立核验）

9 个 `FINAL_OK` 运行：`T6_torso_global_v2`、`T6_head_full_v1`、`T6_clav_exact_v3`、`T6_clav_conic_v1`、`T6_clav_conic_solver_v2`、`T6_clav_boundary_theorem_v6`、`T6_clav_gamma_complete_v11`、`T6_hand_lr_exact_v6`、`T6_cross_18_v2`。

| 运行 | exit | runner_all_ok | result.all_ok | `-X utf8 -I` | inputs pre/post | 输入数 | 脚本 SHA-256（meta = 快照文件） | stdout/stderr 字节 |
|---|---|---|---|---|---|---|---|---|
| `T6_torso_global_v2` | 0 | true | true | true | true/true | 6 | `32a8970900a137b4…` 一致 | 314 / 0 |
| `T6_head_full_v1` | 0 | true | true | true | true/true | 6 | `67155ff1f9709609…` 一致 | 149 / 0 |
| `T6_clav_exact_v3` | 0 | true | true | true | true/true | 3 | `32b6c0abdc10665e…` 一致 | 58 / 0 |
| `T6_clav_conic_v1` | 0 | true | true | true | true/true | 3 | `4aa45e0c1be4b607…` 一致 | 60 / 0 |
| `T6_clav_conic_solver_v2` | 0 | true | true | true | true/true | 4 | `8f09a6ad180899f4…` 一致 | 311 / 0 |
| `T6_clav_boundary_theorem_v6` | 0 | true | true | true | true/true | 6 | `4bb3ae06136c38dd…` 一致 | 104 / 0 |
| `T6_clav_gamma_complete_v11` | 0 | true | true | true | true/true | 4 | `5f9149d4a7e846fc…` 一致 | 125 / 0 |
| `T6_hand_lr_exact_v6` | 0 | true | true | true | true/true | 5 | `33e862a1cddade4e…` 一致 | 141 / 0 |
| `T6_cross_18_v2` | 0 | true | true | true | true/true | 7 | `6e3c181290546613…` 一致 | 185 / 0 |

- 9/9：`exit_code=0`、`runner_all_ok=true`、`result.json.all_ok=true`、`uses_utf8_I=true`、`inputs_pre_ok=true`、`inputs_post_ok=true`、`timed_out=false`。
- 9/9 运行 `meta.json` 记录的脚本 SHA-256 与公开快照 `11-research-scripts-and-oracles/` 对应脚本文件的实际 SHA-256 **逐一相等**。
- 9 个脚本与 `isolation_runner.py` 均存在于公开快照。
- 隔离运行器关键语义（`isolation_runner.py`）：`cmd=[sys.executable,"-X","utf8","-I","-B",priv_script]`；设置 `TMP/TEMP/TMPDIR/HOME/USERPROFILE/PYTHONDONTWRITEBYTECODE/PYTHONHASHSEED` 与 `T4_TASK_*/T5_TASK_*`；输入前后双 SHA 核验；非零退出即失败；`result_json_all_ok` 与 `runner_all_ok` 双判。**隔离与失败语义实现正确**。
- 独立重跑（见 15 报告）：6/9 脚本在审计目录重跑 exit 0 且结果与发布逐字段一致；3/9 因公开快照缺 `t4_poly` 与 T4 冻结日志无法原样重跑（非运行真实性问题，属公开包自包含性缺口）。

## 4. 结论

- 实际运行 **34 次**：24 失败迭代 + 9 最终成功 + 1 撤回；README"35 次"为真实文档错误（E 级），不影响运行证据真实性。
- 最终 9 次运行真实性：**PASS（A 级）**——退出码、结果、脚本哈希、输入前后哈希、UTF-8 隔离标志全部独立核验通过。
- 撤回运行 `T6_clav_boundary_theorem_v2` 保留且状态标注正确。
