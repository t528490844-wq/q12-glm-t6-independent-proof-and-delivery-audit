# 16 · T4/T5 历史冻结基线独立核验

- **审计对象**：T5 冻结交付包 `Q12-P2.1-Fourth-Round-Evidence-Verification-And-Proof-Closure`（168 文件）、T4 冻结输入包 `Q12-P2.1-Fourth-Round-Proof-Closure`（364 文件）、T6 快照 `01-frozen-baseline/baseline-recheck.json`
- **审计脚本**：`audit-scripts/audit_07_baseline.py`（只读遍历与哈希，不写入 T4/T5 任何文件）
- **审计输出**：`17-T5-166-ITEM-HASH-RECHECK.csv`（166 行）、`audit-runs/baseline-audit.json`
- **结论：PASS（证据等级 A）**

## 1. T5 冻结包（168 文件）

| 项 | 声明 | 独立实测 | 一致 |
|---|---|---|---|
| 文件数 | 168 | **168** | 是 |
| 总字节 | 1,376,043 | **1,376,043** | 是 |
| 聚合 SHA-256（按 `sha256␠␠path` 排序行拼接后哈希） | `71f1f91190fb13d0ce5cc331aba206f48e533d4e01a38ced546ff12f02ad69e0` | **`71f1f91190fb13d0ce5cc331aba206f48e533d4e01a38ced546ff12f02ad69e0`** | 是 |
| `20-SHA256SUMS.txt` 行数 | 166 | **166** | 是 |
| 166 行逐项哈希匹配 | 166/166 零漂移 | **166/166 全部 `OK`**（`17-T5-166-ITEM-HASH-RECHECK.csv`） | 是 |
| 未被 SHA256SUMS 收录的文件 | 2（两清单自身） | `19-manifest.json`、`20-SHA256SUMS.txt` | 是 |
| 清单声明的门禁结论 | `G-P2F-PROOF=NOT PASS`、`G2_authorized=false` | 读取 `19-manifest.json` 一致 | 是 |

## 2. T4 冻结包（364 文件）

| 项 | 声明 | 独立实测 | 一致 |
|---|---|---|---|
| 文件数 | 364 | **364** | 是 |
| 总字节 | 13,889,365 | **13,889,365** | 是 |
| 聚合 SHA-256 | `2cf122d1845f80492ddaa031c4552db7d5576cbd3b46a0fde27636380ec5262d` | **`2cf122d1845f80492ddaa031c4552db7d5576cbd3b46a0fde27636380ec5262d`** | 是 |
| `20-SHA256SUMS.txt` 行数 | 363 | **363** | 是 |
| 哈希匹配 | 362/363 匹配，1 项已知失配 `T5-FROZEN-01` | **362 匹配 / 1 失配** | 是 |
| 失配项 | `14-automated-consistency-audit.json`：清单记 `02b11e6b…`，盘上实际 `1ce622d8…` | 实测完全一致（listed `02b11e6be21429cb8af2c428b1ab7b9bd621e152a1778ced1159b3b268b97bf3`，actual `1ce622d8a27b3d9ff23a5b2a7c2c8d833a6360af941634c2f2091ee2505e1532`） | 是 |
| 未被 SHA256SUMS 收录 | `20-SHA256SUMS.txt` 自身 | 一致 | 是 |
| `T5-FROZEN-01` 是否原样保留 | 是（记录不修改） | **是**：该文件未被修改（盘上哈希仍为 `1ce622d8…`），清单/镜像仍记旧哈希 `02b11e6b…`；T5 `19-manifest.json` 的 `frozen_integrity_finding` 记录 `DEFECT_RECORDED_NOT_MODIFIED` | 是 |

## 3. T6 自述基线复核与独立实测的一致性

`01-frozen-baseline/baseline-recheck.json` 声明：

- `t5_file_count=168`、`t5_total_bytes=1376043`、`t5_aggregate_sha256_from_t6_baseline=71f1f911…`、`t5_sha256sums_lines=166`、`t5_sha256sums_mismatches=[]`、`t5_readonly_unchanged=true`；
- `t4_frozen_aggregate_sha256=2cf122d1…`、`t4_snapshot_sha256sums_lines=363`、`t4_snapshot_mismatches=[14-automated-consistency-audit.json]`、`t4_known_defect="T5-FROZEN-01: ... recorded, not modified"`。

**独立实测与上述全部一致**（`t6_claim_matches_independent=true`），T6 未虚报基线状态，也未修改冻结包。

## 4. 说明与限制

- 审计只读遍历 T4/T5 冻结目录并计算哈希，未写入、未移动、未删除任何文件（T5/T4 聚合哈希与 `T5-FROZEN-01` 盘上哈希核验前后一致）。
- 聚合 SHA 计算方式与 T5 `freeze_t4_input.py` 的定义一致：对按相对路径排序的 `"{sha256}  {path}"` 行以 `\n` 连接后取 SHA-256（含两清单文件）。
- 未访问生产代码或开发工作区；仅访问 T4/T5 冻结交付包与 T6 公开快照。

## 5. 结论

- T5 冻结包：168 文件 / 1,376,043 字节 / 聚合 `71f1f911…` / 166 行哈希零漂移 —— **PASS（A）**。
- T4 冻结包：364 文件 / 13,889,365 字节 / 聚合 `2cf122d1…` / 362 匹配 + 1 项已知 `T5-FROZEN-01` 原样保留 —— **PASS（A）**。
- T6 基线自述与独立实测一致。
