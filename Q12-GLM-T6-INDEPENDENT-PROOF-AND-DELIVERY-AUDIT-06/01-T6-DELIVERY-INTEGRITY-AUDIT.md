# 01 · T6 交付包完整性独立审计

- **审计对象**：T6 固定公开快照（GitHub Pages，`Q12-P2.1-T6-Four-Proof-Gaps-Closure-And-Exactness-Readiness`）
- **访问时间（UTC）**：2026-12-26T14:00:40Z（抓取日志 `audit-input/fetch-log.json`）
- **输入目录**：`audit-input/t6-public-snapshot/`（只读副本，244 次 HTTP GET 全部 200）
- **审计脚本**：`audit-scripts/fetch_public_snapshot_parallel.py`、`audit-scripts/audit_01_integrity.py`
- **审计输出**：`02-T6-FILE-HASH-RECHECK.csv`（243 行）、`03-T6-MISSING-EXTRA-AND-MISMATCH-REPORT.csv`（34 行）、`audit-runs/integrity-summary.json`
- **结论：PASS（证据等级 A）**

## 1. 输入取得情况

| 项 | 值 |
|---|---|
| base URL | `https://t528490844-wq.github.io/q12-p2.1-t6-four-proof-gaps-closure/Q12-P2.1-T6-Four-Proof-Gaps-Closure-And-Exactness-Readiness/` |
| 取得文件数 | 244（manifest 列出的 241 件 + `manifest.json` + `SHA256SUMS.txt` + `README.md`） |
| HTTP 状态 | 244/244 = 200 |
| 无法取得 / 无法解析 | 0 / 0 |
| 本地快照路径 | `audit-input/t6-public-snapshot/` |
| 工具/环境 | Python 3.13.14（`-X utf8 -I`），Windows；无第三方网络/校验库，哈希用标准库 `hashlib` |

## 2. 总文件数与字节数（独立重算）

| 口径 | 声明值 | 独立实测值 | 一致 |
|---|---|---|---|
| 交付包全部文件 | 243 件 | **243 件** | 是 |
| 全部文件总字节 | 5,366,350 | **5,366,350** | 是 |
| 排除两清单后文件 | 241 件 | **241 件** | 是 |
| 排除两清单后字节 | 5,292,804 | **5,292,804** | 是 |
| `manifest.json` 字节 | — | **43,746** | — |
| `SHA256SUMS.txt` 字节 | — | **29,800** | — |
| 差值 5,366,350 − 5,292,804 | 73,546 | **73,546** | 是 |
| 两清单字节和 43,746 + 29,800 | 73,546 | **73,546** | 是 |

**73,546 的逐字节解释（非算术凑数）**：`manifest.json` 实际 43,746 字节，`SHA256SUMS.txt` 实际 29,800 字节，二者之和恰为 73,546 字节；而 5,366,350 − 5,292,804 = 73,546。即"全部 243 件"与"排除两清单 241 件"的差值完全由这两个清单文件自身的实际字节数解释，无任何未解释字节。`manifest.json` 的 `file_count_excluding_two_manifests = 241`、`total_bytes_excluding_two_manifests = 5,292,804` 与独立实测一致。

## 3. 缺失 / 额外 / 重复 / 路径异常 / 空文件

- 磁盘实际 243 文件与 `manifest.json` 的 241 条、`SHA256SUMS.txt` 的 242 行（241 件 + 清单自身）三方路径集合比对：
  - 241 件普通文件：`OK`（磁盘字节、SHA-256 与 manifest、SHA256SUMS 三方完全一致），见 `02-T6-FILE-HASH-RECHECK.csv`。
  - `manifest.json`：`SELF_REFERENTIAL_EXCLUDED_FROM_MANIFEST`（不在自身 files 表内，属正常自指排除；被 `SHA256SUMS.txt` 收录且哈希一致）。
  - `SHA256SUMS.txt`：`SELF_REFERENTIAL_LISTED_IN_SUMS`（收录自身，哈希一致）。
  - 缺失：0；额外（不在 manifest）：0；SHA256SUMS 重复路径：0；路径异常（绝对路径 / `..` / 反斜杠 / 双斜杠）：0。
- 0 字节文件 34 个，全部为 `12-execution-logs/*/logs__stdout.log` 或 `logs__stderr.log` 空日志流（进程该流无输出时正常产生），归类为 `empty_log_stream_benign`，**不构成硬问题**；硬问题数 `hard_issue_count = 0`。明细见 `03-T6-MISSING-EXTRA-AND-MISMATCH-REPORT.csv`。

## 4. 关键文件 SHA-256（独立重算）

| 文件 | 字节 | SHA-256 |
|---|---|---|
| `README.md` | 4,237 | `d1313e6676abf87e9fca97bf725685eb0c5ec6371ba0978ab3daa4bc278a7b84` |
| `manifest.json` | 43,746 | `e5a83daa201ac59849d6918970084abb2d02914487421202d9d5edc2a14aa721` |
| `SHA256SUMS.txt` | 29,800 | `fe0ac44ea07ac7cc4edc6621b8e0b955105ce33a8b8a53706facd8746a6c2ed6` |
| `PROOF-OBLIGATION-MATRIX-216.json` | 1,990,624 | `77eddbf54df03b8931b887f7262f154b9f370c3e95dfcc4958ddcac35b14f764` |
| `18-PART-CROSS-EXACTNESS-AUDIT.md` | 2,884 | `1b60f96a7f8810ddce1cae7cca8c38c94c1f3cbf5e626db40d609a4cd6d7df03` |
| `G-P2F-PROOF-GATE-REASSESSMENT.md` | 2,077 | `562b8c5ccb256fcfbb212fa7717822ebf39be7cb29f7afaa036ae3b0981a66ab` |
| `TORSO-GLOBAL-CANDIDATE-COMPLETENESS-PROOF.md` | 3,779 | `19a46f022e534c08af6efd7e9957fb2c4207307e9f4c023870bea04c84df247a` |
| `HEAD-FULL-PARAMETER-FAMILY-PROOF.md` | 2,610 | `4c6f256883bbb78122ff2645fc49fb79dbbf34954d45c5b12504adeac6de0418` |
| `CLAV-GAMMA-EXACT-CANDIDATE-PROOF.md` | 3,058 | `a014403de898521ab27c2c89b6bf0149de8f7655cdae774a56e83b09cce32cf6` |
| `HAND-LR-PALM-TRANSCENDENTAL-PROOF.md` | 3,021 | `44ed9360665ff69384cb54de70c45e75d019064b1173a37b3abf6e89fc1349bb` |
| `UNIFIED-EXACT-ALGORITHM-SPECIFICATION.md` | 3,874 | `4720971a9180e9ebfb113af536cbe8926ea5ea38cdc361d7a2214d31304ff36a` |
| `COUNTEREXAMPLE-AND-DEGENERACY-MATRIX.json` | 23,635 | `e3710401ad4bb914f8dcf997bbe437f2ba1a865e9d5de36c5a45f44d65a12fa1` |
| `PROOF-CERTIFICATE-INDEX.json` | 12,218 | `bd67499bb494d51f34c7b79dc968a48f132c38690a18b52c4d5632995ef7425a` |
| `INDEPENDENT-REPRODUCTION-REPORT.md` | 3,277 | `9d5a2bde66a93ed75b870f31da2fe80ad6b73700004b470f81a8bfaa6ae06490` |
| `EXECUTION-AND-FAILURE-LOG.md` | 6,702 | `8f6ed39b8da3ef3f16f0494d83368636ae55e11a688b3a2c3a495664702205cc` |
| `OWNER-DECISION-AND-AUTHORIZATION-BOUNDARY.md` | 1,685 | `d77938ac0dcd8fe2b8fbce98f58cc1315ec7e0e1e10d4544b78c4e048668da7d` |
| `UNRESOLVED-PROOF-GAPS.md` | 2,221 | `d2df26c4fe25cca29c75c2324b3fcfd2bf3509be43f5fb6b17fd209c4b1584b1` |

（17 份交付主文件全部在上述快照内且与 manifest/SHA256SUMS 一致；完整 243 行见 `02-T6-FILE-HASH-RECHECK.csv`。）

## 5. README / manifest / SHA256SUMS 口径一致性

| 口径项 | README | manifest.json | SHA256SUMS.txt | 独立实测 | 判定 |
|---|---|---|---|---|---|
| 文件总数（全部） | 未声明 | 241（排除两清单）+ 2 清单 = 243 | 242 行（241 + 自身） | 243 | 一致（README 未声明该项） |
| 字节数 | 未声明 | 5,292,804（排除两清单） | — | 5,366,350 全部 / 5,292,804 排除 | 一致 |
| 门禁结论 | `G-P2F-PROOF = NOT PASS`、`G2_authorized = false`（README §一、§五） | `gate_conclusion` 相同 | — | 与 `G-P2F-PROOF-GATE-REASSESSMENT.md` 相同 | 一致 |
| 最终 9 个运行 | README §四"最终 9 个运行 exit_code=0" | `final_runs` 9 个 | — | `12-execution-logs/EXECUTION-SUMMARY.json` 9 个 FINAL_OK | 一致 |
| 运行总数 | **README 第 43 行写"全部 35 次运行"** | — | — | **实际 34 次**（`EXECUTION-SUMMARY.json` `run_count=34`、34 个运行目录） | **不一致（文档口径缺陷，见 09/14 报告）** |

**结论**：交付包 243 件 / 5,366,350 字节 / 排除两清单 241 件 / 5,292,804 字节 / 差值 73,546 字节全部独立证实；哈希零漂移、无缺失/额外/重复/路径异常，**完整性审计 PASS（A 级）**。唯一发现的口径不一致是 README 第 43 行"35 次运行"与实际 34 次不符（不影响文件完整性，但属真实文档错误，详见 `14-9-FINAL-RUNS-INDEPENDENT-RECHECK.md`）。
