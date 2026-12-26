# 10 · 18 部件组合精确性独立审计

- **审计对象**：`18-PART-CROSS-EXACTNESS-AUDIT.md`、`T6_cross_18_v2/out__result.json`、`t6_cross_18_parts.py`、`UNIFIED-EXACT-ALGORITHM-SPECIFICATION.md`
- **审计脚本**：`audit-scripts/audit_02_recount.py`、`audit-scripts/audit_08_cross_check.py`（从零重写谓词）
- **审计输出**：`audit-runs/18part-recount.json`、`audit-runs/cross18-independent.json`
- **独立结论：PARTIAL（证据等级 A）**

## 1. 跨部件核验项逐项结果

| 核验项 | T6 声明 | 独立核验 | 等级 |
|---|---|---|---|
| WRIST_L(14)/FOREARM_L(12) 重叠见证 | 15 个，首个 `(-51/200, 41/500, -3/50)`，`EXACT_RATIONAL_OVERLAP_CONFIRMED` | 从零重写谓词在独立局部网格重搜：**恰 15 个**，首个见证完全一致；且几何上该点即 WRIST_L 椭球中心 `-wrist`，位于 FOREARM_L 锥台 `t=1` 端面内，重叠真实存在 | A |
| `MUTEX_MASK` 语义 | `0x00000060 = bits 5,6 = part_id 6,7`，不禁止 14/12 重叠 | 位分解正确（`0x60=0b01100000` → bit5/bit6）；T6 明确"除非政策另行禁止，不构成缺陷"，未擅自判定政策 | A |
| TORSO_SHELL(6)/TORSO_INNER(7) 互斥 | `rho_shell ≥ 93/100·R(y)`、`rho_inner ≤ 86/100·R(y)`，间隙 `7/100·R(y) > 0` | 独立复算间隙 `93/100−86/100=7/100`；`R(y)>0` 于 `[-3/10,1/2]`（五段结点与端点值均 >0）；互斥成立 | A |
| 11 对对接缝重叠见证 | (1,2),(2,3),(3,5),(5,9),(9,11),(11,13),(13,15),(14,12),(15,17),(6,18),(7,18) | 独立从零谓词逐对验证：**11/11 见证点同时属于两部件**（含 TORSO 非整数幂段用 80 位 Decimal 复算、HAND 胶囊精确有理 + 掌心高精度复算） | A |
| (1,3) 不重叠说明 | HEAD 最低 y=0.76，CLAV 最高 y≈0.633 | 独立复算：HEAD 椭球 `y ∈ [0.9−0.14, 0.9+0.14]=[0.76,1.04]`；CLAV 顶点 `y=0.575`、底 `y=0.468`，最高 `0.575`（考虑半径 `0.06` 的端面仍 ≤ 0.635 < 0.76）→ 不重叠，未列为接缝对正确 | A |
| 组合精确性整体 | PARTIAL（不得由单部件推断整体） | 6/7/16/17 全域精确 SDF 未闭环，故 18 部件整体组合精确性不能声称成立；其余部件仅继承局部结论。判定正确 | A |
| 逐行状态 | 表内 part 1 = PARTIAL、6/7 = PARTIAL、16/17 = CONDITIONAL | 与 216 矩阵一致；**汇总计数 14/2/2 错误，正确为 13/3/2**（见 `09-18-PART-STATUS-COUNT-DISCREPANCY.md`） | E（对汇总） |

## 2. 独立重写谓词的范围与限制

- 独立实现基于 `t6_cross_18_parts.py` 中转录自 `q12/regions.js` 与 `q12/ruleVersion.js` 的几何常量（HEAD/NECK/CLAV/DELT/ARM/PELVIS/PALM/手指/拇指），**不导入任何 T6 模块**。
- 有理部件（1,2,3,4,5,8–15,18）用精确 `Fraction`；TORSO(6/7) 非整数幂与 HAND(16/17) 掌心用 80 位 Decimal 复算；见证点均远离边界，结论稳健。
- 限制：未访问生产 `q12/regions.js` 源文件（隔离要求），常量转写自公开脚本；若公开脚本转写有误，本审计无法发现——但 T4/T5 已对 `regions.js` 做过多轮冻结核验，且 T6 公开包声明 `frozen_inputs_sha256`。

## 3. 结论

- 18 部件组合精确性：**PARTIAL**（独立确认）。
- 跨部件见证（15 个 14/12 重叠、11 对接缝、6/7 互斥）：**全部独立复现（A 级）**。
- 逐行状态正确；汇总计数 14/2/2 为真实统计错误（见 09 报告），不影响组合精确性 PARTIAL 与门禁 NOT PASS 的结论。
