#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""半导体设备主张可复现性阶梯审计器 v1.0（C-S1 零硬件阶段）

问题：ASML/TSMC/北方华创的「AI 优化光刻 / CoWoS 认证 / 1 个硅原子直径均匀性」类主张，
大多停在发布会/年报层——没有公开工件就无法复现审计。本审计器把「可复现性」本身量化成阶梯：

  R0 发布会/新闻稿（无技术参数）
  R1 技术文档/年报数字（有参数、无原始数据）
  R2 公开基准数据（测量记录/数据集可获取）
  R3 公开工件（代码+数据+步骤可复现）
  R4 独立第三方复现（公开）

R 级由台账布尔字段单调判定（预注册，docs/审计方法.md，不许事后挪）：
  third_party -> R4；public_artifact -> R3；public_data -> R2；public_params -> R1；否则 R0

判据：
  J1 负对照：声明了公开工件（代码+数据+步骤）的条目必须评到 R3+，否则审计器 REFUTED
  J2 效果类主张（AI 优化/全球领先/可量化收益）且 R<=1 -> 记 limitation「不可审计」
  J3 metric 口径缺失（metric_declared=0）-> E0 + 违规「口径缺失」
  J4 阶梯单调性：字段蕴含关系（artifact 必蕴含 data、data 必蕴含 params），否则记数据违规

零依赖（Python 3.8+ 标准库）。
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys

EFFECT_KEYWORDS = ("AI 优化", "AI×", "AI x", "可量化收益", "全球领先", "good progress", "领先")
R_LABELS = {0: "R0 发布会/新闻稿", 1: "R1 技术文档/年报", 2: "R2 公开基准数据",
            3: "R3 公开工件", 4: "R4 第三方复现"}


def _flag(v):
    return str(v).strip().lower() in ("1", "true", "yes", "y")


def score_r(row):
    """由布尔字段单调判定 R 级（不看措辞，只看可核验物）。"""
    if _flag(row.get("third_party")):
        return 4
    if _flag(row.get("public_artifact")):
        return 3
    if _flag(row.get("public_data")):
        return 2
    if _flag(row.get("public_params")):
        return 1
    return 0


def audit_row(row):
    violations, limitations, notes = [], [], []
    row = {k: (v.strip() if isinstance(v, str) else v) for k, v in row.items()}
    r_level = score_r(row)

    # J4 单调性：artifact ⊂ data ⊂ params
    if _flag(row.get("public_artifact")) and not _flag(row.get("public_data")):
        violations.append("J4 字段单调性：声明工件但无数据（artifact 必蕴含 data）")
    if _flag(row.get("public_data")) and not _flag(row.get("public_params")):
        violations.append("J4 字段单调性：声明数据但无参数（data 必蕴含 params）")

    # J3 口径
    evidence = row.get("evidence", "E0").upper()
    if not _flag(row.get("metric_declared")):
        evidence = "E0"
        violations.append("J3 metric 口径缺失 -> E0")

    # J2 效果主张 + 低可复现 -> limitation
    claim = row.get("claim", "")
    if any(k in claim for k in EFFECT_KEYWORDS) and r_level <= 1:
        limitations.append(f"效果主张停在 {R_LABELS[r_level]}，无公开评测工件 -> 不可审计")

    # J1 负对照
    if row.get("claim_type") == "neg_control":
        notes.append("负对照条目")
        if r_level < 3:
            violations.append(f"J1 负对照失败：声明公开工件却评到 {R_LABELS[r_level]}（应 >= R3）-> 审计器 REFUTED")

    return {"id": row.get("id", "?"), "vendor": row.get("vendor", "?"),
            "claim": claim, "r_level": r_level, "r_label": R_LABELS[r_level],
            "grade": evidence, "violations": violations,
            "limitations": limitations, "notes": notes}


def audit_file(path):
    with open(path, encoding="utf-8-sig") as f:
        rows = [r for r in csv.DictReader(f) if any(r.values())]
    results = [audit_row(r) for r in rows]
    neg = [r for r in results if "负对照" in "".join(r["notes"])]
    neg_ok = all(r["r_level"] >= 3 and not any("REFUTED" in v for v in r["violations"]) for r in neg) and neg
    return {"n": len(results), "results": results,
            "neg_control": "PASS" if neg_ok else "REFUTED",
            "n_limitations": sum(len(r["limitations"]) for r in results),
            "n_violations": sum(len(r["violations"]) for r in results)}


def limitation_report(out):
    """输出 limitation 文档草稿文本（J2 结果集中呈现）。"""
    lines = ["# 可复现性 limitation 清单（自动生成）", ""]
    for r in out["results"]:
        for lim in r["limitations"]:
            lines.append(f"- **{r['id']} {r['vendor']}**：{r['claim'][:40]}… — {lim}")
        for v in r["violations"]:
            lines.append(f"- **{r['id']} {r['vendor']}**：[违规] {v}")
    if len(lines) == 2:
        lines.append("-（无）")
    return "\n".join(lines) + "\n"


def main(argv=None):
    ap = argparse.ArgumentParser(description="半导体设备主张可复现性阶梯审计")
    ap.add_argument("--claims-file", default=os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "ledger", "claims.csv"))
    ap.add_argument("--mode", choices=["audit", "limitation"], default="audit")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    out = audit_file(args.claims_file)
    if args.mode == "limitation":
        sys.stdout.write(limitation_report(out))
        return 0
    if args.json:
        json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
        sys.stdout.write("\n")
    else:
        print(f"台账 {out['n']} 条；负对照 {out['neg_control']}；"
              f"limitation {out['n_limitations']} 条；违规 {out['n_violations']} 条")
        for r in out["results"]:
            print(f"  {r['id']} {r['vendor']}: {r['r_label']} / {r['grade']}")
            for lim in r["limitations"]:
                print(f"      ! {lim}")
            for v in r["violations"]:
                print(f"      - {v}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
