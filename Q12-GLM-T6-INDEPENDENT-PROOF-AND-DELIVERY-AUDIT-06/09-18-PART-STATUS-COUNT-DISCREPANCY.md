# 09 · 18 部件状态计数矛盾专项审计

- **审计对象**：`18-PART-CROSS-EXACTNESS-AUDIT.md`、`README.md`、`G-P2F-PROOF-GATE-REASSESSMENT.md`、`12-execution-logs/T6_cross_18_v2/out__result.json`、`PROOF-OBLIGATION-MATRIX-216.json`、`11-research-scripts-and-oracles/t6_cross_18_parts.py`
- **审计脚本**：`audit-scripts/audit_02_recount.py`
- **审计输出**：`08-18-PART-STATUS-RECOUNT.csv`、`audit-runs/18part-recount.json`
- **结论：真实统计错误（证据等级 E）**

## 1. 矛盾事实（四处证据对照）

| 来源 | part 1 (HEAD) 状态 | 计数（PROVEN / PARTIAL / CONDITIONAL） |
|---|---|---|
| `18-PART-CROSS-EXACTNESS-AUDIT.md` 明细表第 14 行 | **PARTIAL** | 按行重数：**13 / 3 / 2** |
| `18-PART-CROSS-EXACTNESS-AUDIT.md` 第 3 行、第 28 行（汇总行） | —（汇总未点名） | 写 **14 / 2 / 2** |
| `README.md` 第 17 行 | —（未点名） | 写 **14 / 2 / 2**（"2 PARTIAL（6,7）"） |
| `G-P2F-PROOF-GATE-REASSESSMENT.md` 第 26 行 | — | 写 **14 / 2 / 2** |
| `T6_cross_18_v2/out__result.json` `part_status_matrix` part 1 | **PROVEN** | `status_counts` = **14 / 2 / 2** |
| 同上 part 1 的 `evidence` 字符串 | 自述 `"UG-HEAD-01-REMAIN symbolic Sturm conditions NOT-PROVEN"` | — |
| `PROOF-OBLIGATION-MATRIX-216.json` `part_t6_verdicts["1"]` | **PARTIAL** | — |
| `HEAD-FULL-PARAMETER-FAMILY-PROOF.md` 标题状态 | **PARTIAL** | — |
| `t6_cross_18_parts.py` 第 303 行 | 硬编码 `"PROVEN"` | `status_counts` 由该硬编码矩阵统计（第 341–342 行） |

独立重数（`audit_02_recount.py`）：

- 从 18 部件文档明细表逐行重数：`PROVEN 13 / PARTIAL 3（1, 6, 7）/ CONDITIONAL 2（16, 17）`；
- 从 `out__result.json` `part_status_matrix` 重数：`PROVEN 14 / PARTIAL 2 / CONDITIONAL 2`；
- 从 216 矩阵 `part_t6_verdicts` 读取：part 1 = PARTIAL、part 3 = PROVEN、6/7 = PARTIAL、16/17 = CONDITIONAL，其余 12 部件为 `UNCHANGED_FROM_T4`（在 T4/T5 已为 PROVEN）。

## 2. 判定：真实统计错误（非分类口径差异、非证据不足）

1. **唯一分歧点**是 part 1（HEAD）。按 18 部件文档自身的明细表、HEAD 证明文档、216 矩阵三处，part 1 都是 **PARTIAL**；而 `t6_cross_18_parts.py` 第 303 行把 part 1 硬编码为 `"PROVEN"`，且同一行的证据字符串自己写着 `UG-HEAD-01-REMAIN symbolic Sturm conditions NOT-PROVEN`——**状态字面与其自身证据直接冲突**。
2. 不存在任何"分类口径"可以解释：没有政策或定义把 HEAD 的 PARTIAL 归入 PROVEN；216 矩阵的 `part_t6_verdicts` 也明确为 PARTIAL；18 部件文档第 45 行"其余 14 部件可继承 PROVEN 局部结论"同样把 part 1 误算进"其余 14 部件"（实际"除 6,7,16,17 外"的 14 件中 part 1 为 PARTIAL，真正 PROVEN 为 13 件）。
3. 因此这是**结果 JSON 中一个硬编码字面量错误**，并被 README、18 部件文档汇总行、门禁报告逐层复述，形成"明细 13/3/2 vs 汇总 14/2/2"的真实统计错误（E 级）。
4. **影响评估**：
   - 不影响门禁结论：无论 13 还是 14 件 PROVEN，均未达到 18/18，`G-P2F-PROOF = NOT PASS` 不变；六个复杂部件（1,3,6,7,16,17）中仅 CLAV(3) 闭环，gate 2 仍 NOT PASS；L4/L5 仍 0。
   - 但"14 PROVEN"不得作为事实引用；任何后续审查/裁定应以**逐行状态**（part 1 = PARTIAL；正确计数 13 PROVEN / 3 PARTIAL / 2 CONDITIONAL）为准，并要求 T6 交付方更正 `t6_cross_18_parts.py` 第 303 行、`out__result.json` `part_status_matrix`/`status_counts` 及 README/18 部件文档/门禁报告中的汇总数字（属文档与结果更正，不涉及生产代码或冻结包）。

## 3. 结论

- **判定：真实统计错误**。
- 正确计数（研究层，按逐行状态）：**PROVEN 13 / PARTIAL 3（1 HEAD, 6 TORSO_SHELL, 7 TORSO_INNER）/ CONDITIONAL 2（16 HAND_L, 17 HAND_R）**。
- 错误来源：`t6_cross_18_parts.py:303` 将 part 1 硬编码为 `PROVEN`，与同条证据字符串及 18 部件明细表、216 矩阵、HEAD 文档矛盾；汇总文档复述该错误。
- 门禁影响：无（`G-P2F-PROOF = NOT PASS` 不变）；但汇总口径必须更正后才能作为后续证据引用。
