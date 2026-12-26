# HEAD 全参数族证明（UG-HEAD-01）

- **状态：PARTIAL**（全参数族次数与首项系数常数性 PROVEN；显式符号 Sturm QF 条件 NOT-PROVEN）
- 证据运行：`T6_head_full_v1`（exit 0, all_ok=true, 486 节点插值）；脚本 `t6_head_full_family.py`

## 1. 参数域与冻结几何

`C.HEAD={c=[0,9/10,1/100], rx=49/400, ry=7/50, rz=31/250}`。`v=(y-cy)/ry`，Piece I `v∈[-1,1/4]`，`J(v)=4/5+(1/5)S((4/5)(v+1))`；Piece II `v∈[1/4,1]`，`J=1`。`G(v)=J(v)²(1-v²)`。

`C(λ,v)=pu²rx²(λ+rz²)² + pv²rz²(λ+rx²)² - G(v)(λ+rx²)²(λ+rz²)²`（`deg_λ C=4`）；
`L_corr(λ,v)=(2ry²v-2ry·py_off)-λG'(v)`（`deg_λ L=1`）。参数域为 `(pu,pv,py_off)∈R³`（`pu=p_x-c_x` 等偏移）。

## 2. 全参数族次数与首项系数常数性（PROVEN）

参数多项式次数界：`deg_pu=8, deg_pv=8, deg_py=5`；在 `9×9×6=486` 个精确有理节点上插值，验证每个非首项单项式系数恒为零：

| 分段 | `deg_v R` | 首项系数（参数无关、非零） | 非首项系数 |
|---|---|---|---|
| Piece I | **36** | `24552223374152018104523564253184/867361737988403547205962240695953369140625` | `{}` |
| Piece II | **6** | `23532201/3906250000000000` | `{}` |

结论：对所有 `(pu,pv,py_off)∈R³`，`deg_v Res_λ(C,L_corr)` 恒为 36（Piece I）/ 6（Piece II），首项系数不消失、次数不下降。

## 3. RCF 可判定性（PROVEN_MATHEMATICALLY，未实现）

HEAD 几何常量为有理数；对任意有理 `p=(px,py,pz)`、`delta>0`，谓词 `near ⇔ d(p,Omega_HEAD) <= delta` 是实闭域一阶句子，由 Tarski–Seidenberg QE/CAD 可判定并有限终止。T6 **未实现**该 QE 求解器。

## 4. 极点、退化与 T5 对应

- `rx²≠rz²`；T5 未除法 Lagrange 系统分析表明仅 Piece I `axis_py_at_center` 极点可行（见 T5 `04-HEAD-...` 与 `T5_head_poles_v3`）。
- 首项系数为常数非零 ⇒ 全参数族不存在次数下降分支；重根由平方自由化处理（T5 已给 12 组特化）。
- T5 的 36/6 次数界、极点分类与 12 组 Sturm 特化证据在本轮被全族首项系数常数性覆盖其“次数恒定”部分；12 组特化仍**不得**冒充全参数族 Sturm 决策链。

## 5. 最小剩余命题

`UG-HEAD-01-REMAIN`（**NOT-PROVEN**）：计算关于 `(pu,pv,py_off,delta)` 的显式无量词多项式符号条件布尔组合，等价于完整符号 Sturm 链符号模式与候选完备性；并据此给出可执行的全参数族候选枚举与伪根/不可行候选排除算法。首项系数常数性已证，但完整符号 Sturm 决策链尚未完成。
