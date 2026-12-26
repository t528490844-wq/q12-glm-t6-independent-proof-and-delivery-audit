# 07 · HAND_L/R 独立数学证明审计（UG-HAND-01 / 路径 B）

- **审计对象**：`HAND-LR-PALM-TRANSCENDENTAL-PROOF.md`（SHA `44ed9360…`）、`T6_hand_lr_exact_v6` 结果 JSON、`t6_hand_lr_exact.py`
- **独立审计脚本**：`audit-scripts/audit_06_math_checks.py`（`hand_checks`，独立 Decimal 高精度 + 独立有理 binary64 复算）
- **T6 声明状态**：CONDITIONAL / PARTIAL
- **独立结论：CONDITIONAL（证据等级：超越域/非凸/镜像/冲突复现为 A；全域 SDF 与路径 B 候选完备性 NOT PROVEN 为 A）**

## 1. 超越域论证（`K=Q(c)`）独立核验

- `alpha = 21/100` 为非零代数数；`e^{iα}` 由 Lindemann–Weierstrass 定理超越。
- 若 `c=cos α` 代数，则 `sin α = ±√(1−c²)` 代数，从而 `e^{iα}=c+i·sin α` 代数，矛盾；故 `c` 超越，`sin α` 同理。
- 因 `c²+sin²=1`，`K=Q(c)` 含 `sin α`，`trdeg(K/Q)=1`；掌心椭球二次型 `E_s` 的系数 `A,B,C` 属于 `Q(c)` 而非 `Q`（`det(AC−B²)=1/(rx²rz²)` 为有理常数，独立代数恒等成立）。
- **结论**：超越域论证正确（A 级）。

## 2. 左右手分别审计与子原语

| 手 | s | 子原语 | 掌心 | 手指胶囊 | 拇指胶囊 | 非凸见证 | 镜像等距 |
|---|---|---|---|---|---|---|---|
| HAND_L (16) | −1 | 11 | 1 | 8 | 2 | 10/10 | 显式验证 |
| HAND_R (17) | +1 | 11 | 1 | 8 | 2 | 10/10 | 显式验证 |

- 独立读取发布结果 JSON：`hand_separate_audits` 两手均 `primitive_count=11`、`nonconvex_witnesses=10`、`all_20_capsules_nonconvex=true`。
- 独立重跑 `t6_hand_lr_exact.py` exit 0，结果逐字段与发布一致（含镜像验证 `mirror_ok=true`、两手各 10 个非凸见证的判定）。
- 非凸见证构造逻辑核验（脚本第 222–252 行）：对每个 `ra>rb` 的锥台胶囊，在 `t=1` 折痕两侧取有理点 `P1(t=1−h)`、`P2(t=1+η)`（半径用 `rat_sqrt_below` 取有理下界保证在胶囊内），验证中点 `M=(P1+P2)/2` 不在胶囊内（精确 `Fraction` 判定）。**每手 10 个胶囊全部找到见证，20/20 成立（A 级）**。
- 镜像等距：脚本对 11 个子原语逐一检查 `x→−x` 对称与参数相等，并对掌心在 2 个测试点用认证区间比较 `E_{−1}(lx,lz,y)` 与 `E_{+1}(−lx,lz,y)` 的区间完全相等；`mirror_ok=true`。非"默认对称假设"，而是显式验证（A 级）。

## 3. binary64 语义冲突最小复现（路径 B）

- 独立复算：`c2 = 8809319326216999/9007199254740992`、`s2 = 7510559418148679/36028797018963968`（`F(float(cos 0.21))`、`F(float(sin 0.21))`），`c2²+s2²−1 = 56437094652196033/1298074214633706907132624082305024`，与发布逐字符一致（A 级）。
- 冲突见证点（左右手各一，`y=−7/50, z=17/250, lz=0`，`lx≈0.0270…`）：
  - 独立用 100 位 Decimal 计算精确掌心二次型（`cos/sin(0.21)` 高精度 + 精确有理半径）：`E−1 ≈ −3.048177164989…` < 0，**精确 membership = true**；
  - 用发布的有理 `c2,s2` 复算 binary64 公式：`E64−1 > 0`，**binary64 membership = false**；
  - 与发布 `exact_membership=true`、`binary64_membership=false` 一致。**语义冲突最小复现独立确认（A 级）**。
- 路径 B 状态：T6 保持 `CONDITIONAL`，未擅自加 epsilon/容差/回退，提交 Owner 裁定（`OWNER-DECISION-AND-AUTHORIZATION-BOUNDARY.md` §2.1）。**处理合规**。

## 4. 未闭环项与不过度声称核查

| 项 | T6 声明 | 审计判定 |
|---|---|---|
| palm–胶囊交线完整分层 | NOT-PROVEN | 未实现；文档与结果 JSON `global_exact_union_sdf_decision_over_Q(c): NOT-PROVEN` 一致（A） |
| 环弧/端盖/接缝/多根/退化 Sturm 完备性 | NOT-PROVEN | 未实现（A） |
| 路径 B 候选完备性与有限终止 | NOT-PROVEN / CONDITIONAL | 未实现，待 Owner 语义裁定（A） |
| `Q(c)` 上并集精确 SDF | NOT-PROVEN | 未实现（A） |
| 是否把 CONDITIONAL 写成 PROVEN | 否 | README/18 部件表/216 矩阵均为 CONDITIONAL（A） |
| L4/L5 | NOT-RUN | 未提升（A） |

## 5. 结论

- `UG-HAND-01`：**CONDITIONAL / PARTIAL**（独立确认）。
- 已证部分（超越域 `Q(c)`、左右手分别审计、11 子原语/手、20/20 胶囊非凸见证、镜像等距显式验证、binary64 语义冲突最小复现、`delta64` 精确值）：**独立确认（A 级）**。
- 未证部分（palm–胶囊交线分层与 Sturm 完备性、路径 B 候选完备性、`Q(c)` 上全域精确 SDF）：**NOT PROVEN**（独立确认）。
- 路径 B 维持 **CONDITIONAL**，须 Owner 裁定 binary64 语义绑定。
