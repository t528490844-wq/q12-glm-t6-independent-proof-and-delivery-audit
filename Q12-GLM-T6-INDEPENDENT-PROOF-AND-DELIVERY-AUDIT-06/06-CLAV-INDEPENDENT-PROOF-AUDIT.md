# 06 · CLAV 独立数学证明审计（UG-CLAV-01）

- **审计对象**：`CLAV-GAMMA-EXACT-CANDIDATE-PROOF.md`（SHA `a014403d…`）、`T6_clav_exact_v3`、`T6_clav_conic_v1`、`T6_clav_conic_solver_v2`、`T6_clav_boundary_theorem_v6`、`T6_clav_gamma_complete_v11` 结果 JSON 与对应脚本
- **独立审计脚本**：`audit-scripts/audit_06_math_checks.py`（`clav_checks`，从零实现投影、精确代数比较与因式分解验证，不导入 T6 模块）
- **T6 声明状态**：PROVEN（研究层）
- **独立结论：PROVEN（研究层，证据等级 A；L4/L5 仍 NOT-RUN）**

## 1. 几何常数独立复算

| 量 | 值 | 独立复算 |
|---|---|---|
| `A` | `(0, 23/40, 0)` | 与脚本一致 |
| `d_R` | `(29/125, −107/1000, 1/250)` | 由 `BR−A=(232/1000, 468/1000−575/1000, 4/1000)` 复算一致 |
| `d_L` | `(−29/125, −107/1000, 1/250)` | 一致 |
| `L2 = |d_R|²` | `65289/1000000` | 独立复算一致 |
| `r(t)` | `29/500 + t/500`（`RA=58/1000, RB=60/1000, dr=1/500`） | 一致 |
| `g = d_R·d_L` | `−42359/1000000 < 0` | 独立复算一致 |
| `C0 = −2·RA·dr/(L2+dr²)` | `−232/65293` | 独立复算一致 |

Ω_R、Ω_L 均为"线性半径严格递增的截锥 + 平端盖"，是凸紧集，每侧恰好 3 个闭式分层（侧面 `S_s` + 端盖 `D_s^0, D_s^1`）。

## 2. 早期错误声明撤回审计

- `T6_clav_boundary_theorem_v2` 曾声称 `S_R∩S_L ⊂ I₀`（并集内部），脚本断言通过；T6 后续复核发现该声明**错误**：
  - 法锥引理只排除平行外法向（`n_L = k n_R, k<0` 时属 `I₀`）；
  - 在 `x=0` 分量上存在横截交点（`n_R=(−a,b,c), n_L=(a,b,c)`，`a≠0` 时 `n_R×n_L≠0`），存在共同外方向 `v=(0,b,c)`，该点确在并集边界 `∂(Ω_R∪Ω_L)` 上。
- **审计核验**：
  1. `12-execution-logs/T6_clav_boundary_theorem_v2/` 目录保留，`EXECUTION-SUMMARY.json` 记录 `retracted_runs={"T6_clav_boundary_theorem_v2":"RETRACTED_SUPERSEDED_BY_v6"}`；`T6_clav_boundary_theorem.py` 文件头（第 4–28 行）与结果 JSON `retraction` 字段（`status: RETRACTED_NORETAINED`）均记录撤回原因。
  2. 撤回正确性独立确认：在 `x=0` 平面上，令 `q=A+s·(0,1,0)`，圆锥方程给出 `aa·s²+bb·s+cc=0`（`aa>0, cc<0 ⇒ 两根异号`），取 `s=(−bb−√disc)/(2aa)` 得 `s≈−0.0641`、`t_R=t_L=s·d_R[1]/L2≈0.1051∈(0,1)`；独立数值核验 `n_R×n_L≠0`、`v=n_R+n_L` 满足 `v·n_R=v·n_L≈0.02219>0`，故该点不是内点而是并集边界点。**旧声明确实为假，撤回是必要的且已如实保留证据**。
- **结论**：撤回处理合规（保留 v2 日志、未删除、文档与结果 JSON 双记录），新定理 v6 的修正方向正确（A 级）。

## 3. 并集投影定理 `T6-CLAV-UNION-PROJ` 独立核验

- 命题：`dist(p, Ω_R∪Ω_L) = min(dist(p,Ω_R), dist(p,Ω_L))`；若 `q*` 是 `p` 在 `Ω_s` 上的投影且 `d_s ≤ d_other`，则 `q* ∈ ∂Ω_s \ int(Ω_other) ⊆ ∂(Ω_R∪Ω_L)`。
- 独立推理核验：`d(p, A∪B)=min(d(p,A),d(p,B))` 恒真；若 `q*∈int(Ω_other)`，则线段 `(p,q*)` 上靠近 `q*` 的点仍在 `Ω_other` 内且距 `p` 更近，与 `d_other ≥ d_s` 矛盾；反之并集边界任一点距离不小于 `min(d_s,d_other)`。**证明成立（A 级）**。
- 候选数：每侧 3 个闭式分层（侧面关于 t 的严格凸二次函数 + 两端盖圆盘投影）+ 内部 `d=0`，共 6 个候选上界，无需四次/二次曲线 Sturm 即可判定 SDF。**结构正确（A 级）**。

## 4. 独立从零实现核验（14 组测试 + 因式分解）

独立实现（`audit_06_math_checks.py` v2）：对每侧完整实现"内部 / 轴线段 / 侧面凸二次极小 / 两端盖投影"三分层取最小，并用**平方自由多根式标准形**（`MR` 类，不依赖 T6 的 `QE` 表示）比较精确代数数值。

| 核验项 | 结果 | 等级 |
|---|---|---|
| 14 组测试 `d²_R` 精确值匹配 | **14/14** | A |
| 14 组测试 `d²_L` 精确值匹配 | **14/14** | A |
| 获胜侧 `winning_side` 匹配 | **14/14** | A |
| 获胜分层 `winning_stratum`（`S_R/S_L/D_R^i/D_L^i/INTERIOR`）匹配 | **14/14** | A |
| 三元决策 `delta2_below / delta2_above / exact_on_rational_d2` 匹配 | **14/14** | A |
| 因式分解 `f_R−f_L = −(ξ−η)[(L2+dr²)(ξ+η)+2ra·dr]` 在 9×9×9=729 个有理网格点逐点精确成立 | 729/729 | A |
| 精确等号（`q0`、`A_center`、`between_cones`、`axis_R/L` 的 `ON_DELTA`） | 独立复算一致 | A |

> 说明：审计脚本 v1 曾因自身实现不完整（只算侧面候选、未含端盖与轴/内部分支）得到 9/14、10/14 的假失配；v2 按 T6 定理的完整三分层重写后 14/14 全匹配。**该失配是审计脚本自身问题，不是 T6 数据问题**，特此记录以保持审计透明。

## 5. 其余运行与证据核查

| 运行 | 内容 | 独立核查 | 等级 |
|---|---|---|---|
| `T6_clav_exact_v3` | 11 组候选/遮挡检查，`occluded_candidates=16` | 独立重跑 exit 0，结果与发布一致；脚本可复现 | A |
| `T6_clav_conic_v1` | 因式分解、C0、13 类分层 | 独立重跑 exit 0，结果一致；因式分解另经独立 729 点验证 | A |
| `T6_clav_conic_solver_v2` | 6 个 conic 分层 2D KKT + Sturm（`P_deg=4`，2 实根，全部 CERTIFIED） | 依赖 `t4_poly`，公开快照内**无法原样重跑**（见 15 报告）；结论为交叉核验用，不是并集 SDF 决策所必需；独立未复算该 conic Sturm 求解器 | C（未独立重算） |
| `T6_clav_boundary_theorem_v6` | 撤回 + 法锥引理 + 横截见证 | 依赖 `t4_poly` 无法原样重跑；但撤回内容与法锥下界 `42359/272037500` 经独立算术与推理核验一致 | B |
| `T6_clav_gamma_complete_v11` | 14 测试 + 272 边界网格点精确下界 + 遮挡 | 独立重跑 exit 0，结果逐字段一致（仅外部哈希字段差异）；独立实现 14/14 匹配 | A |

## 6. 结论

- `UG-CLAV-01`（CLAV 并集精确 SDF 的 Γ 6 候选、遮挡剔除、精确等号、有限终止）：**PROVEN（研究层）**，独立确认（A 级）。
- 早期错误声明 `T6_clav_boundary_theorem_v2` 的撤回**处理合规、证据保留、修正定理正确**。
- 限制：`L4` 正式测试、`L5` 生产证书仍 `NOT-RUN`；`T6_clav_conic_solver_v2` 与 `T6_clav_boundary_theorem_v6` 因快照缺 `t4_poly` 无法原样重跑（不改变 PROVEN（研究层）结论，但属公开包自包含性缺口）。
