# C-S1 可复现性审计结果 v1.0

> 日期：2026-12-22 · 代码：`tools/claim_repro_audit.py` · 复现：`python -m unittest discover tests`

## 1. 判据结果

| 判据 | 实测 | 判定 |
|---|---|---|
| J1 负对照 | S-11（工件齐备）→ R3 | PASS |
| J2 效果主张 limitation | S-02 CoWoS「good progress」/ S-03 ASML×Mistral「AI 优化光刻」/ S-09「AI×EDA 可量化收益」均 R0 → 不可审计 | PASS |
| J3 口径缺失 | 7 条违规（S-02/03/05/06/07/08/09） | PASS |
| J4 单调性 | 无违规 | PASS |

## 2. 阶梯分布（11 条）

| R 级 | 条目 | 含义 |
|---|---|---|
| R0 ×5 | S-02/03/05/07/08/09 中的 6 条效果与无参数宣称 | 发布会层，不可复现审计 |
| R1 ×3 | S-01 CoWoS 5.5 认证、S-04 High NA 出货、S-06 1 硅原子均匀性 | 年报/文档层，有数字无原始数据 |
| R2 ×1 | S-10 出口管制（政策文本公开） | 可核验 |
| R3 ×1 | S-11 负对照（构造体） | 审计器锚点 |

**核心发现**：「AI 优化光刻」「CoWoS good progress」「AI×EDA 可量化收益」全部 R0——不是说它们错，
是**无公开评测工件，第三方无法复现审计**。北方华创「1 个硅原子直径」有参数但**统计口径缺失**
（1σ? range? 哪段 CD?）——数字惊人但不可比（S-06 记 E0）。

## 3. Limitation 文档

自动生成：`python tools/claim_repro_audit.py --mode limitation`（3 条效果主张 limitation + 7 条口径违规）。

## 4. C-S2 实测（EXTERNAL_NOT_RUN）

薄膜均匀性 ±5% 对比 + 零部件 10000h 可靠性，外协五件套已冻结于 `external/`。
均匀性一律 1σ 与 range 双口径登记（防 S-06 式假象）。
