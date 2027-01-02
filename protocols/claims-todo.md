# claims 待登记清单（自动扫描，非结论）

本文件由 `frontier-watch/tools/claim_scan.py` **v0.8.3** 生成，扫描日 2027-01-02。
本次参数：`max_files=14, max_tables=20, schema=on`
**它不是结论，也不判定真伪**——只是把带数字的表述摆出来，让作者决定哪些要登记。

> 版本行的用途：扫描规则变更会改变候选集合（v0.8.2 补量级信号时 13 仓 131 → 160）。
> 清单若由旧版生成，它列出的候选就不完整，而**未列出的数字无法被审阅**。

## 为什么要有这一步

`protocols/claims.json` 为空时，CI 门禁必然通过。这意味着**接入不等于受约束**：
真正的约束从第一条 claim 登记开始。本清单是那个起点。

规则：**未登记进 `claims.json` 的量化表述，对外不构成结论。**

## 扫描范围

本次扫描 6 个 Markdown 文件、2 个表格/JSON 台账文件，共命中 12 条量化表述候选
（Markdown 10 条，台账 2 条）。

台账也算候选，是因为**宣称为不因换了文件格式就不算宣称**。把数字写进 `ledger/*.csv`
或 `registry/*.json` 不会让它消失，只会让只扫 Markdown 的工具漏掉它。

| 位置 | 来源 | 建议 kind | 信号 | 摘录 |
|---|---|---|---|---|
| `README.md:28` | Markdown | stat_test | pct | \| [`external/`](external/) \| C-S2 外协五件套（±5% 均匀性 + 10000h 可靠性，EXTERNAL_NOT_RUN） \| |
| `docs/RESULTS.md:18` | Markdown | stat_test | mult | \| R0 ×5 \| S-02/03/05/07/08/09 中的 6 条效果与无参数宣称 \| 发布会层，不可复现审计 \| |
| `docs/RESULTS.md:19` | Markdown | stat_test | mult | \| R1 ×3 \| S-01 CoWoS 5.5 认证、S-04 High NA 出货、S-06 1 硅原子均匀性 \| 年报/文档层，有数字无原始数据 \| |
| `docs/RESULTS.md:20` | Markdown | stat_test | mult | \| R2 ×1 \| S-10 出口管制（政策文本公开） \| 可核验 \| |
| `docs/RESULTS.md:21` | Markdown | stat_test | mult | \| R3 ×1 \| S-11 负对照（构造体） \| 审计器锚点 \| |
| `docs/RESULTS.md:33` | Markdown | stat_test | pct | 薄膜均匀性 ±5% 对比 + 零部件 10000h 可靠性，外协五件套已冻结于 `external/`。 |
| `docs/审计方法.md:11` | Markdown | stat_test | pct | \| C-S2 实验室实测 \| 薄膜均匀性对比（±5%）+ 零部件 10000h 可靠性 \| **EXTERNAL_NOT_RUN**（机时门，走外协） \| |
| `docs/审计方法.md:36` | Markdown | stat_test | pct | - **J1** 薄膜均匀性：国产 vs Applied Materials 同类型差 **±5%** 内 = 可复现 E2（立项书原判据） |
| `external/PREREGISTRATION.md:15` | Markdown | stat_test | magnitude | - 设备：国产薄膜设备 1 台 + AMAT 同类型 1 台（或同厂对照机时） |
| `external/PREREGISTRATION.md:23` | Markdown | stat_test | pct | \| **J1 主判据** \| 薄膜均匀性差 **±5%** 内（1σ 与 range 各自对比）= 可复现 E2 \| 立项书原判据 \| |
| `ledger/claims.csv:5` | 台账 | stat_test | magnitude | High NA EUV 共出货 8 台、6 台客户运行 |
| `ledger/claims.csv:9` | 台账 | stat_test | pct | 国产替代率在先进制程 > 30% |


## 怎么处理每一条

三种处置，选一种写进 `protocols/claims.json`：

| 处置 | 含义 | 示例 |
|---|---|---|
| 登记为 claim | 这是对外结论，需满足协议字段 | `{"id": "...", "kind": "stat_test", "evidence": "docs/RESULTS.md", ...}` |
| 标 `kind: general` | 是描述性数字，不构成结论 | 阈值、预算、参数设定 |
| 从文档删除 | 既不是结论又不该保留 | 无来源的漂亮数字 |

字段要求见 [docs/90-unified-ci.md](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/90-unified-ci.md)，
阈值依据见 [docs/91-field-calibration.md](https://github.com/YIMENGLAOSHI/frontier-watch/blob/main/docs/91-field-calibration.md)。

**来自台账的候选**多一道工序：台账是自有权威记录，`protocols/claims.json` 只是门禁桥接。
桥接时不要复制台账全文，只登记那些**对外会被人引用**的行；台账其余行留在原地，
但它们同样受这条约束：未桥接 = 对外不构成结论。

## 建议 kind 的局限

自动给出的 `agent_eval` / `stat_test` 只是按上下文词猜的：

- 猜成 `agent_eval` 但本仓没有 k 次重复试验 → 应改 `stat_test` 或 `general`
- 猜成 `stat_test` 但其实是预注册阈值 → 应改 `general`

## 扫描器的已知漏报与误报

- **漏**：中文数字（"三倍""一半"）、区间表述（"60 到 80"）、表格跨行的数值
- **漏**：纯数值列（如 `energy_density_wh_kg=400`）没有百分号或倍数时抓不到，需人工看台账
- **误**：预注册判据表里的阈值、预算表里的金额、审计判据（如 `≥20%` 是判据不是结果）
- **误**：`data/*.json` 类原始采集数据里的统计量，不是本仓宣称

清单里出现不等于有问题；清单里不出现也不等于没问题。

**位置带 ⚠ 前缀的**：该路径在仓库文件树里不存在。登记前必须换成仓库内真实路径，否则 `evidence` 会指向不存在的文件，门禁无法核对。

## 当前状态

12 条候选，**均未登记**。在登记之前，本仓的量化结论对外不成立。

