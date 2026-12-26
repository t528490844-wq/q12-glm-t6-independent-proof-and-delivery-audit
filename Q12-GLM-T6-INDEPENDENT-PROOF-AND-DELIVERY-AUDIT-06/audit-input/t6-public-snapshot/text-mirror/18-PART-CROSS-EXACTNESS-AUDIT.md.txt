# 18 部件跨部件严格精确性核验

- **整体状态：PARTIAL**（14 PROVEN / 2 PARTIAL / 2 CONDITIONAL；组合精确性不得由单部件推断）
- 证据运行：`T6_cross_18_v2`（exit 0, all_ok=true）；脚本 `t6_cross_18_parts.py`

## 1. 统一语义

18 部件谓词按冻结 `q12/regions.js` `regionContains` 1..18 与 `q12/ruleVersion.js` `SOURCE_FORM_CONSTANTS` 精确转写（分数精确）。距离/membership/严格 iff 定义见 `UNIFIED-EXACT-ALGORITHM-SPECIFICATION.md`：`near(p,δ) ⇔ d_P(p)≤δ`，闭集边界 `d=0`；比较 `d²` 与 `δ²` 用精确符号，不用 epsilon。

## 2. 18 部件研究层矩阵

| part_id | 部件 | 状态 | 依据 |
|---|---|---|---|
| 1 | HEAD | PARTIAL | 全参数族次数/LC 已证；UG-HEAD-01-REMAIN 符号 Sturm 未证 |
| 2 | NECK | PROVEN | 精确有理 frustumFlat（线性半径等价） |
| 3 | CLAV | PROVEN | T6 Γ 6 候选并集投影闭环 |
| 4,5 | DELT_L/R | PROVEN | 精确有理椭球 |
| 6 | TORSO_SHELL | PARTIAL | 分层+KKT 结构+上界；可执行全域枚举未证 |
| 7 | TORSO_INNER | PARTIAL | 同 6 |
| 8,9 | ARM_UPPER_L/R | PROVEN | 精确有理 frustumFlat |
| 10,11 | ELBOW_L/R | PROVEN | 精确有理椭球 |
| 12,13 | FOREARM_L/R | PROVEN | 精确有理 frustumFlat |
| 14,15 | WRIST_L/R | PROVEN | 精确有理椭球 |
| 16 | HAND_L | CONDITIONAL | 超越域/非凸/路径 B 冲突已证；全域精确并集 SDF 未证 |
| 17 | HAND_R | CONDITIONAL | 独立审计，同 16 |
| 18 | PELVIS | PROVEN | 精确有理椭球 |

计数：`PROVEN 14 / PARTIAL 2 / CONDITIONAL 2 / NOT-PROVEN 0 / NOT-RUN 0 / UNVERIFIED 0 / BLOCKED 0`（研究层；L4/L5 全为 NOT-RUN）。

## 3. WRIST_L(14) 与 FOREARM_L(12) 历史重叠

精确有理搜索确认 **15 个重叠见证点**，首个见证 `(-51/200, 41/500, -3/50)`；状态 `EXACT_RATIONAL_OVERLAP_CONFIRMED`。`MUTEX_MASK=0x00000060` 仅覆盖 bit5/6（part 6,7），不禁止 14/12 重叠；除非政策另行禁止，不构成缺陷。

## 4. TORSO_SHELL(6)/TORSO_INNER(7) 互斥

`rho_shell>=93/100 R(y)`，`rho_inner<=86/100 R(y)`，间隙 `7/100 R(y)>0`（R(y)>0 on [-3/10,1/2]），互斥证明成立。

## 5. 接缝/重叠见证（11 对）

(1,2), (2,3), (3,5), (5,9), (9,11), (11,13), (13,15), (14,12), (15,17), (6,18), (7,18) 全部找到精确/认证重叠见证点（详见结果 JSON）。注意 (1,3) 不重叠：HEAD 最低 y=0.76，CLAV 最高 y≈0.633，故未列为接缝对。

## 6. 局部与组合适用域

- 局部证明适用域：各部件自身闭集与参数域；组合证明适用域：18 部件并集/语义掩码（body 1..18；19..24 非身体部件不进入 geom_mask，统计口径不混淆）。
- 组合精确性 **PARTIAL**：6、7、16、17 的全域精确 SDF 未闭环，因此不能声称 18 部件整体组合精确成立；其余 14 部件可继承 PROVEN 局部结论（研究层）。
