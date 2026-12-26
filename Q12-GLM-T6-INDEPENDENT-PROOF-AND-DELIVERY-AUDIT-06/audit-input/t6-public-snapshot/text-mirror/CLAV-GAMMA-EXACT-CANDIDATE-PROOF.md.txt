# CLAV Γ 精确候选算法闭环（UG-CLAV-01）

- **状态：PROVEN（研究层）**；L4 正式测试 / L5 生产证书 `NOT-RUN`
- 证据运行：`T6_clav_exact_v3`、`T6_clav_conic_v1`、`T6_clav_conic_solver_v2`、`T6_clav_boundary_theorem_v6`、`T6_clav_gamma_complete_v11`

## 1. 几何与精确参数

`A=(0,23/40,0)`；`d_R=(29/125,-107/1000,1/250)`，`d_L=(-29/125,-107/1000,1/250)`；`L2=65289/1000000`；`r(t)=29/500+t/500`（严格递增线性半径），`dr=1/500`；两端平端盖。`Omega_R`、`Omega_L` 均为凸紧集，各由 3 个闭式分层组成：侧面 `S_s`（关于 t 的严格凸二次函数）与两端盖 `D_s^0, D_s^1`。

## 2. 早期声明撤回（保留记录，不删除）

`T6_clav_boundary_theorem_v2` 曾声称“`S_R∩S_L` 全部位于 `I₀`、不在并集边界”。该声明**已撤回**（`RETRACTED_NORETAINED`）：法锥引理仅排除平行外法向；`x=0` 分量上存在横截交点，`n_R` 与 `n_L` 不平行（`cross≠0`），`n_R+n_L` 为共同外方向，故这些点确在并集边界上。

法锥引理：`d_R·d_L=-42359/1000000<0`，`n_R·d_R<0`，`n_L·d_R>0`（解析严格下界 `42359/272037500`），故 `S_R∩S_L` 上平行外法向只能反向（属 `I₀`），横截点留在边界。

## 3. 并集投影定理 `T6-CLAV-UNION-PROJ`（PROVEN）

`dist(p, Omega_R∪Omega_L) = min(dist(p,Omega_R), dist(p,Omega_L))`。若 `q*` 是 `p` 在 `Omega_s` 上的投影且 `dist(p,Omega_s)<=dist(p,Omega_other)`，则 `q*∈∂Omega_s \ int(Omega_other) ⊆ ∂(Omega_R∪Omega_L)`；否则 `q*` 在另一实心内部会导出更近点矛盾。反之并集边界上任一点距离不小于该最小值。因此 **Γ 候选仅需 6 个闭式分层**：`S_R, D_R^0, D_R^1, S_L, D_L^0, D_L^1`；候选上界 **6**。

## 4. 平面二次曲线分层与精确决策（独立结构分析）

侧面交线精确分解：`f_R - f_L = -(ξ-η)[(L2+dr²)(ξ+η)+2 ra dr]`，`S_R∩S_L` 为两条平面二次曲线 `x=0` 与 `w·(d_R+d_L)=C0·L2`（`C0=-232/65293`，`C0·L2=-1893381/8161625000`），1331 点精确网格验证。对 6 个 conic 分层构造 2D KKT 一元多项式 + Sturm 决策器：`P_deg=4`，2 个隔离实根，测试点 `p=(0,2/5,0), delta=1/100` 下 accepted=0，全部 `CERTIFIED`。该分层用于独立交叉核验，不是并集 SDF 决策所必需。

## 5. 遮挡剔除、精确等号与有限终止

- 遮挡剔除：保留候选 `q*` 满足 `q*∉int(Omega_other)`（认证），不会误删真实最优；被另一实心严格遮挡的候选可安全剔除。
- 精确等号：`d²∈Q(√Q)`，与 `delta²` 用精确符号比较，无浮点/epsilon；`q0`、`A_center` 命中 `ON_DELTA`，14 组参数三元决策（below / on / above）全部通过。
- 独立验证：在精确多根式代数 `Alg` 中生成 272 个边界网格点，与闭式 `d²` 比较零违例（`grid_comparisons_unresolved=0`）。
- 有限终止：6 个闭式候选（侧面二次函数闭式极小点 + 端盖圆盘投影），无需迭代；conic Sturm 次数固定 4，有限终止。
