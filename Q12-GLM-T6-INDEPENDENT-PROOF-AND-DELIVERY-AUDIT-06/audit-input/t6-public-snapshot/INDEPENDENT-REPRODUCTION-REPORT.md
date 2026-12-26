# 独立复现报告

## 1. 环境与基线

- `python -X utf8 -I`；Windows；工作目录 `.t6_isolated_work`（独立于 T5/T4 与生产代码）。
- T5 只读快照 168 文件 / 1,376,043 字节 / `71f1f91190fb13d0ce5cc331aba206f48e533d4e01a38ced546ff12f02ad69e0`；T4 冻结输入 364 文件 / 13,889,365 字节 / `2cf122d1845f80492ddaa031c4552db7d5576cbd3b46a0fde27636380ec5262d`。
- T6 复核 T5 目录 `20-SHA256SUMS.txt` 166/166 零漂移；T4 快照 362/363 匹配，唯一失配 `14-automated-consistency-audit.json` 为已知 `T5-FROZEN-01`，不修改。

## 2. 最终 9 个运行

| 运行 ID | 脚本 | exit | all_ok | 关键输出 |
|---|---|---|---|---|
| `T6_torso_global_v2` | `t6_torso_global.py` | 0 | true | 分层 23/13；上界 11,174,400；L1–L7 单点 |
| `T6_head_full_v1` | `t6_head_full_family.py` | 0 | true | deg 36/6；LC 常数；486 节点 |
| `T6_clav_exact_v3` | `t6_clav_exact.py` | 0 | true | 11 组闭式候选 |
| `T6_clav_conic_v1` | `t6_clav_conic_decomposition.py` | 0 | true | C0=-232/65293；1331 点验证 |
| `T6_clav_conic_solver_v2` | `t6_clav_conic_solver.py` | 0 | true | 6 conic CERTIFIED |
| `T6_clav_boundary_theorem_v6` | `t6_clav_boundary_theorem.py` | 0 | true | 横截见证；撤回记录 |
| `T6_clav_gamma_complete_v11` | `t6_clav_gamma_complete.py` | 0 | true | 14 组；6 候选；272 网格零违例 |
| `T6_hand_lr_exact_v6` | `t6_hand_lr_exact.py` | 0 | true | 超越域；20/20 非凸；L/R 冲突 |
| `T6_cross_18_v2` | `t6_cross_18_parts.py` | 0 | true | 14/2/2；15 重叠见证；11 接缝 |

## 3. 重跑命令模板

```bash
python -X utf8 -I ".t6_isolated_work/scripts/isolation_runner.py" ^
  --task-id <NEW_TASK_ID> ^
  --script ".t6_isolated_work/scripts/<script>.py" ^
  --lib-files <dependencies...> ^
  --inputs-json ".t6_isolated_work/scripts/<inputs>.json" ^
  --timeout-s 600 --require-all-ok
```

- `t6_torso_global.py` / `t6_head_full_family.py` / `t6_clav_exact.py` / `t6_clav_conic_decomposition.py` / `t6_clav_conic_solver.py` / `t6_clav_boundary_theorem.py` / `t6_clav_gamma_complete.py` / `t6_hand_lr_exact.py` 依赖见各自脚本顶部 import；
- `t6_cross_18_parts.py` 需 `--lib-files t6_hand_lr_exact.py t6_torso_global.py`；
- `t6_clav_gamma_complete.py` 需 `--lib-files t6_clav_exact.py`；
- 运行器对输入做前后 SHA 双核验，拒绝覆盖已有 run 目录，非零退出即失败。

## 4. 独立性与有限性说明

- **TORSO**：T6 结构证明独立于 T5 两套实现；T5 双实现 15/15 精确一致保留为案例证据，不冒充全域算法。
- **HEAD**：486 节点精确插值为独立符号/有理验证；非有限特化，证明全参数族次数恒定。
- **CLAV**：主实现（Q(√Q) 闭式）与独立多根式 `Alg` 网格（272 点）交叉检查零违例；早期错误声明已撤回。
- **HAND**：左右手分别审计；binary64 冲突用精确有理区间与 binary64 独立复算。
- **18 部件**：谓词直接转写冻结源码常量；WRIST/FOREARM 重叠为精确有理见证。

## 5. 未复现/未运行项

L4 正式测试、L5 生产软件证书、生产 3 个精确接口实现均 `NOT-RUN`（未授权）。`UG-TORSO-01-REMAIN`、`UG-HEAD-01-REMAIN`、HAND 全域 SDF 与路径 B 候选完备性未实现/未证。
