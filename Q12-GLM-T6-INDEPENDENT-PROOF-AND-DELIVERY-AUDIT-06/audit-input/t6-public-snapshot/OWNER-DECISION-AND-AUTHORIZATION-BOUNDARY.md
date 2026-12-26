# Owner 裁定与授权边界

## 1. 本轮未改变任何 Owner 既有裁定

- 不重开 OD-01～12、24 项 D 政策（含 D-11 A+C、D-20 实施授权）、`OD-P2F-04=not_applicable`、`OD-P2F-05=A0`。
- 不进入 G2、Phase 2/3/5、S1.6；不修改生产代码、`regions.js`、Schema、校验器、正式样例、基线、冻结包。
- 不删除历史证据目录、不做未授权 404 测试；不访问/介入其他研究环境。

## 2. 需要 Owner 裁定的事项（T6 提交，不自行改写）

1. **路径 B binary64 语义冲突**：HAND_L/R 存在点精确 membership=true 而 binary64 membership=false；binary64 旋转 `c²+s²≠1`。既有裁定保留 binary64 实际计算规则、禁止擅自加 epsilon/容差/tie-breaking。需 Owner 明确：严格 iff 在 binary64 语义下如何绑定（精确几何 vs 实际 binary64 计算），以及是否授权相应实现方案。T6 保持 `CONDITIONAL`。
2. **T5-FROZEN-01**：T5 包 `14-automated-consistency-audit.json` 自指漂移，记录不修改；是否需在后续轮次单独出具更正说明由 Owner 决定。
3. **后续研究/实施授权**：TORSO 全域可执行枚举、HEAD 符号 Sturm 条件、HAND 全域 SDF 的进一步研究，以及任何生产接口实现（3 个精确接口）、正式测试、软件证书，均需另行书面授权。
4. **WRIST_L/FOREARM_L 重叠**：已确认属 `MUTEX_MASK=0x60` 允许范围；是否需要政策收紧由 Owner 决定。

## 3. 授权边界结论

本交付仅构成研究层证据与门禁再评估输入；`G-P2F-PROOF = NOT PASS`，`recommend_pass=false`，**不构成 G2 实施授权**。后续由 GPT 独立审查、Owner 最终决定。
