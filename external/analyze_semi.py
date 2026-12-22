#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""C-S2 判定脚本：薄膜均匀性对比 + 零部件可靠性（外协数据 → 判定回执）。

用法：
    python analyze_semi.py --data data_template.csv
    python analyze_semi.py            # 无数据 -> EXTERNAL_NOT_RUN

预注册判据（PREREGISTRATION.md，不许事后挪）：
    J1 主判据：均匀性差 <= 5%（1sigma 与 range 双口径各自对比）
    J4：10000h 失效率差 <= 1 个百分点
    J5：每设备 >= 10 片 -> 否则 INSUFFICIENT_DATA
零依赖（Python 3.8+ 标准库）。
"""
from __future__ import annotations

import argparse
import csv
import json
import os
import sys

J1_MARGIN_PCT = 5.0
J4_MARGIN_PP = 1.0
MIN_WAFERS = 10


def _mean(xs):
    xs = [x for x in xs if x is not None]
    return sum(xs) / len(xs) if xs else None


def analyze(rows):
    if not rows:
        return {"status": "EXTERNAL_NOT_RUN", "reason": "无实测数据（机时门未开）"}
    wafers = [r for r in rows if r.get("wafer_id")]
    parts = [r for r in rows if r.get("part_id")]
    out = {}

    if wafers:
        eqs = {}
        for r in wafers:
            eqs.setdefault(r["equipment"], []).append(r)
        if any(len(v) < MIN_WAFERS for v in eqs.values()):
            return {"status": "INSUFFICIENT_DATA",
                    "per_equipment_wafers": {k: len(v) for k, v in eqs.items()}}
        if len(eqs) < 2:
            return {"status": "INSUFFICIENT_DATA", "reason": "仅 1 台设备，无法对比"}
        stats = {}
        for eq, rs in eqs.items():
            stats[eq] = {
                "n": len(rs),
                "u1s": _mean([_f(r, "uniformity_1sigma_pct") for r in rs]),
                "urange": _mean([_f(r, "uniformity_range_pct") for r in rs]),
                "defect": _mean([_f(r, "defect_density") for r in rs])}
        names = list(stats)
        d1 = abs(stats[names[0]]["u1s"] - stats[names[1]]["u1s"]) if None not in (
            stats[names[0]]["u1s"], stats[names[1]]["u1s"]) else None
        d2 = abs(stats[names[0]]["urange"] - stats[names[1]]["urange"]) if None not in (
            stats[names[0]]["urange"], stats[names[1]]["urange"]) else None
        out["J1_uniformity"] = {
            "per_equipment": stats,
            "abs_diff_1sigma_pct": d1, "abs_diff_range_pct": d2,
            "threshold_pct": J1_MARGIN_PCT,
            "verdict": ("INSUFFICIENT_DATA" if d1 is None or d2 is None else
                        ("PASS" if d1 <= J1_MARGIN_PCT and d2 <= J1_MARGIN_PCT else "FAIL"))}

    if parts:
        groups = {}
        for r in parts:
            groups.setdefault(r.get("part_type", "unknown"), []).append(r)
        rates = {}
        for t, rs in groups.items():
            n = len(rs)
            fail = sum(1 for r in rs if str(r.get("failure", "")).strip() in ("1", "true", "True"))
            rates[t] = {"n": n, "fail_pct": 100.0 * fail / n}
        vals = list(rates.values())
        diff = abs(vals[0]["fail_pct"] - vals[1]["fail_pct"]) if len(vals) >= 2 else None
        out["J4_part_reliability"] = {
            "per_type": rates, "abs_diff_pp": diff, "threshold_pp": J4_MARGIN_PP,
            "verdict": ("INSUFFICIENT_DATA" if diff is None else
                        ("PASS" if diff <= J4_MARGIN_PP else "FAIL"))}

    if not out:
        return {"status": "INSUFFICIENT_DATA", "reason": "既无晶圆行也无零部件行"}
    verdicts = [v.get("verdict") for v in out.values()]
    out["status"] = "RUN"
    out["overall"] = "PASS" if all(v == "PASS" for v in verdicts) else (
        "PARTIAL" if any(v == "PASS" for v in verdicts) else "FAIL")
    return out


def _f(row, key):
    try:
        return float(row.get(key) or "")
    except ValueError:
        return None


def main(argv=None):
    ap = argparse.ArgumentParser(description="C-S2 判定脚本")
    ap.add_argument("--data", default=None)
    args = ap.parse_args(argv)
    rows = []
    if args.data and os.path.exists(args.data):
        with open(args.data, encoding="utf-8-sig") as f:
            rows = [r for r in csv.DictReader(f) if any(r.values())]
    out = analyze(rows)
    json.dump(out, sys.stdout, ensure_ascii=False, indent=2)
    sys.stdout.write("\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
