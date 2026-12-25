# 半导体设备主张可复现性审计 v1.0

> 🏠 [账户主页](https://github.com/YIMENGLAOSHI) ｜ 🗂 [全目录 garden-index](https://github.com/YIMENGLAOSHI/garden-index) ｜ 📜 [运营登记 garden-registry](https://github.com/YIMENGLAOSHI/garden-registry)

> 状态：**RUNNING（执行线，第二批）** ｜ 启动：2026-12-22
> 来源：[`garden-feasibility/scouting`](https://github.com/YIMENGLAOSHI/garden-feasibility) 赛道 08 · Score 3 · Rank 5
> 纪律：所有主张标 E0–E4 与来源日期；无口径 = E0；禁止跨口径比较；不申请专利、不持权益。

## 一句话

把「AI 优化光刻 / CoWoS 认证 / 1 个硅原子直径均匀性」类主张，变成**可机判的可复现性阶梯（R0–R4）+ limitation 清单**，
再用实验室实测补上真正可复现的 E2——填补 G1 可复现实验缺口。

## 为什么立项（三门已过）

- **证据门**：TSMC/ASML 年报 + 北方华创发布均有一手文本可审计；
- **缺口门**：效果主张全部停在 R0/R1（无公开评测工件），「1 硅原子直径」连统计口径都缺；
- **交付门**：第一阶段纯公开文本审计即可交付，无需机时。

## 交付物

| 路径 | 内容 |
|---|---|
| [`tools/claim_repro_audit.py`](tools/claim_repro_audit.py) | 阶梯审计器：R0–R4 单调判定 + J1 负对照 + J2 limitation + J3 口径检查 |
| [`ledger/claims.csv`](ledger/claims.csv) | 11 条台账（TSMC/ASML/北方华创/政策 + 负对照） |
| [`docs/审计方法.md`](docs/审计方法.md) | 预注册判据（冻结） |
| [`docs/RESULTS.md`](docs/RESULTS.md) | C-S1 结果 + 核心发现 |
| [`external/`](external/) | C-S2 外协五件套（±5% 均匀性 + 10000h 可靠性，EXTERNAL_NOT_RUN） |

## 复跑（零依赖）

```bash
# 阶梯审计（预期：负对照 PASS；S-03/S-09 limitation；7 条口径违规）
python tools/claim_repro_audit.py

# limitation 文档草稿
python tools/claim_repro_audit.py --mode limitation

# 外协判定（无数据 -> EXTERNAL_NOT_RUN）
python external/analyze_semi.py

# 测试（10 项）
python -m unittest discover tests -v
```

要求 Python 3.8+，无第三方依赖。

## 预期结果（预先声明，防误读）

1. **R0/R1 ≠ 主张错误**，= 「无公开工件，第三方无法复现审计」——limitation 就是结论；
2. 「1 个硅原子直径」判 E0 是**统计口径缺失**（1σ? range?），不是数字造假指控；
3. **C-S2 是机时门**：实测未跑前不输出国产 vs AMAT 优劣判定。

## 边界

1. 纯公开文本审计，不接触受管制技术资料、不做逆向工程。
2. 不构成投资建议、法律意见或采购结论。
3. 判定阈值预注册于 `docs/审计方法.md`，变更须 append-only 勘误，不许事后挪。
4. 账号统一策略：无偿公开模板，不申请专利、不持权益。
