# Q-12 GLM · T6 独立数学证明与交付完整性审计（`Q12-GLM-T6-INDEPENDENT-PROOF-AND-DELIVERY-AUDIT-06`）

- **审计对象**：开发已发布的 T6 固定公开快照  
  `https://t528490844-wq.github.io/q12-p2.1-t6-four-proof-gaps-closure/Q12-P2.1-T6-Four-Proof-Gaps-Closure-And-Exactness-Readiness/`
- **快照取得（UTC）**：2026-12-26T14:00:40Z（244 次 GET 全部 HTTP 200；241 manifest 文件 + `manifest.json` + `SHA256SUMS.txt` + `README.md`）
- **性质**：独立只读审计；未访问开发工作区/生产代码；未修改 T6/T5/T4 冻结包与生产代码；未执行 G2 / Phase 2/3/5 / S1.6
- **最终门禁结论**：**`G-P2F-PROOF = NOT PASS`；`recommend_pass = false`；`G2_authorized = false`**
- **最终审计结论**：**PARTIAL**（交付完整性 PASS；四项数学证明与门禁状态独立确认；发现 1 项真实统计错误、1 项真实文档错误、公开包自包含性缺口；门禁不变）

## 一、关键结论速览

| 审计项 | 结论 | 等级 | 主要证据 |
|---|---|---|---|
| 243 件交付包完整性 | **PASS** | A | 243 文件 / 5,366,350 字节；排除两清单 241 / 5,292,804；差值 73,546 = 43,746 + 29,800；241/241 哈希一致，硬问题 0 |
| TORSO 证明（UG-TORSO-01） | **PARTIAL** | B/A | 结构/计数/上界复核；可执行全域枚举与最小值等价 NOT PROVEN；15/15 覆盖标志硬编码（D） |
| HEAD 证明（UG-HEAD-01） | **PARTIAL** | A/B | 独立复现 `deg_v=36/6` 与常数 LC（闭式推导）；`UG-HEAD-01-REMAIN` NOT PROVEN |
| CLAV 证明（UG-CLAV-01） | **PROVEN（研究层）** | A/B | 独立 14/14 `d²` 匹配、分层/决策 14/14、因式分解 729 点；撤回 v2 合规 |
| HAND 证明（UG-HAND-01） | **CONDITIONAL / PARTIAL** | A | 超越域、11 子原语/手、20/20 非凸、镜像、`delta64`、冲突见证独立确认 |
| 18 部件计数矛盾 | **真实统计错误** | E | 逐行 13/3/2（part 1=PARTIAL）vs 汇总 14/2/2（脚本硬编码 part 1=PROVEN） |
| 18 部件组合精确性 | **PARTIAL** | A | 15 个 14/12 重叠见证、11 接缝、6/7 互斥独立复现 |
| 216 义务矩阵 | 计数一致，**L4=0 / L5=0** | A | 216 唯一 ID；L1 216 / L2 60 / L3 216；全 216 NOT-PROVEN / NOT-RUN |
| 14 项门禁 | 与 T6 逐项一致；**G-P2F-PROOF = NOT PASS** | A | NOT PASS ×6、NOT PROVEN ×2、NOT RUN ×1、PASS ×1（基线）、BLOCKED ×3 |
| 运行记录（35 vs 34） | 实际 **34 次**；README"35 次"为真实文档错误 | E/A | 24 失败 + 9 最终 + 1 撤回；9/9 最终运行 exit 0 且 all_ok |
| 研究脚本独立复现 | **6/9 成功**；3/9 阻塞（缺 `t4_poly`） | A/B | 6 脚本重跑结果与发布逐字段一致 |
| T4/T5 冻结基线 | **PASS** | A | T5 168/1,376,043/`71f1f911…` 166/166；T4 364/13,889,365/`2cf122d1…`，`T5-FROZEN-01` 原样保留 |

## 二、交付清单（23 项）

| # | 文件/目录 | 说明 |
|---|---|---|
| 1 | `README.md` | 本文件 |
| 2 | `FINAL-INDEPENDENT-AUDIT-REPORT.md` | 最终独立审计报告（13 问、发现、等级、门禁） |
| 3 | `01-T6-DELIVERY-INTEGRITY-AUDIT.md` | 第一优先级：交付包完整性审计 |
| 4 | `02-T6-FILE-HASH-RECHECK.csv` | 243 行逐文件哈希复核 |
| 5 | `03-T6-MISSING-EXTRA-AND-MISMATCH-REPORT.csv` | 34 行问题清单（全为 benign 空日志流） |
| 6 | `04-TORSO-INDEPENDENT-PROOF-AUDIT.md` | TORSO 独立证明审计 |
| 7 | `05-HEAD-INDEPENDENT-PROOF-AUDIT.md` | HEAD 独立证明审计 |
| 8 | `06-CLAV-INDEPENDENT-PROOF-AUDIT.md` | CLAV 独立证明审计（含撤回审计） |
| 9 | `07-HAND-INDEPENDENT-PROOF-AUDIT.md` | HAND 独立证明审计（含路径 B 冲突） |
| 10 | `08-18-PART-STATUS-RECOUNT.csv` | 18 部件三处状态逐行对照 |
| 11 | `09-18-PART-STATUS-COUNT-DISCREPANCY.md` | 计数矛盾专项（判定：真实统计错误） |
| 12 | `10-18-PART-COMPOSITION-EXACTNESS-AUDIT.md` | 18 部件组合精确性审计 |
| 13 | `11-216-OBLIGATION-INDEPENDENT-RECHECK.csv` | 216 行义务独立复核 |
| 14 | `12-14-GATE-INDEPENDENT-RECHECK.md` | 14 项门禁独立复核 |
| 15 | `13-35-RUN-LOG-INTEGRITY-AUDIT.csv` | 34 行运行日志一致性审计 |
| 16 | `14-9-FINAL-RUNS-INDEPENDENT-RECHECK.md` | 运行总数与最终 9 运行真实性 |
| 17 | `15-RESEARCH-SCRIPT-REPRODUCTION-LOG.md` | 研究脚本独立复现日志 |
| 18 | `16-T4-T5-FROZEN-BASELINE-AUDIT.md` | T4/T5 冻结基线核验 |
| 19 | `17-T5-166-ITEM-HASH-RECHECK.csv` | T5 166 项哈希逐行复核 |
| 20 | `EVIDENCE-INDEX.csv` | 证据索引（结论 → 文件 → 哈希 → 等级） |
| 21 | `AUDIT-MANIFEST.json` | 审计产物清单（路径/字节/哈希/用途） |
| 22 | `SHA256SUMS.txt` | 审计产物哈希清单 |
| 23 | `audit-input/`、`audit-scripts/`、`audit-runs/`、`audit-repro/` | 输入副本、全部审计脚本、运行结果与复现产物 |

## 三、目录结构

```
Q12-GLM-T6-INDEPENDENT-PROOF-AND-DELIVERY-AUDIT-06/
├─ README.md / FINAL-INDEPENDENT-AUDIT-REPORT.md
├─ 01..17 报告与 CSV（见上表）
├─ EVIDENCE-INDEX.csv / AUDIT-MANIFEST.json / SHA256SUMS.txt
├─ audit-input/
│  ├─ fetch-log.json                    # 244 次抓取记录（URL/状态/字节/SHA）
│  └─ t6-public-snapshot/               # T6 公开快照只读副本（243 文件）
├─ audit-scripts/                       # 全部审计脚本（见下）
├─ audit-runs/                          # 各审计脚本输出 JSON/日志与复现结果
└─ audit-repro/                         # 复现用脚本副本（含最小补丁）
```

审计脚本（`audit-scripts/`）：

| 脚本 | 用途 |
|---|---|
| `fetch_public_snapshot.py` / `fetch_public_snapshot_parallel.py` | 抓取公开快照（串行版超时后改用 10 线程并行版，244/244 成功） |
| `audit_01_integrity.py` | 243 文件完整性、哈希、清单口径 |
| `audit_02_recount.py` | 18 部件状态重数与矛盾 |
| `audit_03_matrix.py` | 216 义务矩阵独立复核 |
| `audit_04_runs.py` | 34 次运行记录一致性审计 |
| `audit_05_repro.py` | 6 个脚本独立复现 |
| `audit_06_math_checks.py` | 从零独立数学核验（TORSO/HEAD/CLAV/HAND） |
| `audit_07_baseline.py` | T4/T5 冻结基线只读核验 |
| `audit_08_cross_check.py` | 跨部件见证独立验证（15 重叠 + 11 接缝） |
| `audit_09_finalize.py` | 生成 EVIDENCE-INDEX / AUDIT-MANIFEST / SHA256SUMS 并终验 |

## 四、复现方式

```bash
cd "Q12-GLM-T6-INDEPENDENT-PROOF-AND-DELIVERY-AUDIT-06"
python -X utf8 -I audit-scripts/audit_01_integrity.py
python -X utf8 -I audit-scripts/audit_02_recount.py
python -X utf8 -I audit-scripts/audit_03_matrix.py
python -X utf8 -I audit-scripts/audit_04_runs.py
python -X utf8 -I audit-scripts/audit_05_repro.py
python -X utf8 -I audit-scripts/audit_06_math_checks.py
python -X utf8 -I audit-scripts/audit_07_baseline.py
python -X utf8 -I audit-scripts/audit_08_cross_check.py
python -X utf8 -I audit-scripts/audit_09_finalize.py --verify
```

环境：Windows，Python 3.13.x，`-X utf8 -I`（隔离模式），仅标准库。

## 五、审计透明性说明

1. 审计脚本 `audit_06_math_checks.py` 的 v1 自身有两处实现错误（HEAD 结式漏乘 `G(v)` 多项式；CLAV 只算侧面候选未含端盖/轴/内部），导致初始得到 `deg 28/4` 与 `9/14、10/14` 假失配；v2 已修正并 100% 复现 T6 数值。**该失配属审计脚本自身问题，不是 T6 数据问题**，已在 `05`/`06` 报告如实记录。
2. 复现 6 个脚本时只替换了外部文件哈希读取为占位符，计算逻辑未改；补丁脚本 SHA 与快照脚本 SHA 均记录在 `audit-runs/repro-log.json`。
3. 审计全程只读；T4/T5 冻结包哈希核验前后一致；未修改任何 T6/T5/T4 文件。

## 六、权限与停止条件

- 本审计不授予任何工程实施权限；不构成 G2、Phase 2/3/5、S1.6 授权；未修改生产代码、规则、Schema、校验器、正式样例、基线、冻结包或 Owner 裁定。
- 保持 `G-P2F-PROOF = NOT PASS`、`G2_authorized = false`。
- 本报告提交后立即停止，未启动 T7。
