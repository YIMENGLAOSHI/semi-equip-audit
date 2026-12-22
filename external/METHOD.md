# 外协包方法说明（METHOD）— 薄膜均匀性 + 零部件可靠性

> 五件套清单（与 hoptether/external 同构）：

| 文件 | 作用 |
|---|---|
| `PREREGISTRATION.md` | 预注册：判据 J1–J5、双口径登记、判定规则（开跑前冻结） |
| `data_template.csv` | 数据模板：每片/每部件一行，均匀性 1σ 与 range 双列 |
| `analyze_semi.py` | 判定脚本：无数据 EXTERNAL_NOT_RUN / 片数不足 INSUFFICIENT_DATA |
| `BUDGET.md` | 预算档位（全部【假设】未询价），合作方执行 |
| `METHOD.md` | 本清单与执行顺序 |

## 执行顺序

1. 合作方确认机时与报价（BUDGET）→ 台账登记；
2. 冻结本目录（git tag）→ 开跑；
3. 按 data_template.csv 回填实测 → 跑 `analyze_semi.py`；
4. 回执（JSON）连同原始 CSV 提交归档；失败片不得删除。

## 与 C-S1 的关系

C-S1 判「1 个硅原子直径均匀性」E0（统计口径缺失）；本实验强制 1σ 与 range 双口径。
若实测与宣称方向相反，记 H-S1 证伪并回流修订，不得只引通过的部分。
