"""Rebuild Table 3 of the paper (median next-token surprisal by decile of M) from data/.

Standard library only. Run:  python table3.py

The decile edges are the 0, 10, ..., 100 percent points of M (linear interpolation between
order statistics); decile k holds the rows with edge k <= M < edge k+1, the last decile
also holding the rows at the top edge. Each cell is the median surprisal (nats) of its rows.
"""
import csv
import math
import statistics
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"

ROWS = [  # the paper's label, file, margin column
    ("Granite 1B FT F32, R", "rows_textR_granite1b_finetune_f32.csv", "M"),
    ("Granite 1B FT F32, A", "rows_textA_granite1b_finetune_f32.csv", "M"),
    ("Granite 1B FT F32, S", "rows_textS_granite1b_finetune_f32.csv", "M"),
    ("Granite 1B FT Q4_K_M, A", "rows_textA_granite1b_finetune_q4km.csv", "M"),
    ("Granite 3.1 1B, A", "rows_textA_granite31_1b_instruct_q40.csv", "M"),
    ("Granite 3B FT, A", "rows_textA_granite3b_finetune_q4km.csv", "M"),
    ("Granite 3.1 3B, A", "rows_textA_granite31_3b_instruct_q4km.csv", "M"),
    ("OLMoE-1B-7B, A", "rows_textA_olmoe_1b_7b_instruct_q4km.csv", "M"),
    ("Qwen3-30B-A3B, A", "rows_textA_qwen3_30b_a3b_q4km.csv", "M"),
    ("gpt-oss-20b form 1, A", "rows_textA_gptoss_20b_mxfp4.csv", "M_form1"),
]


def columns(name, *keys):
    with open(DATA / name, newline="") as f:
        rows = list(csv.DictReader(f))
    return [[float(r[k]) for r in rows] for k in keys]


def percent_point(sorted_values, q):
    h = (len(sorted_values) - 1) * q
    lo = math.floor(h)
    hi = min(lo + 1, len(sorted_values) - 1)
    return sorted_values[lo] + (h - lo) * (sorted_values[hi] - sorted_values[lo])


def decile_medians(m, s):
    ordered = sorted(m)
    edges = [percent_point(ordered, k / 10) for k in range(11)]
    out = []
    for k in range(10):
        last = k == 9
        cell = [y for x, y in zip(m, s) if edges[k] <= x and (x <= edges[k + 1] if last else x < edges[k + 1])]
        out.append(statistics.median(cell))
    return out


if __name__ == "__main__":
    print("TABLE 3. Median next-token surprisal (nats) by decile of M, decile 1 (least decisive) to 10.")
    print(" | ".join(["Model file, text"] + [str(k) for k in range(1, 11)]))
    for label, name, mcol in ROWS:
        s, m = columns(name, "s", mcol)
        print(" | ".join([label] + ["%.3f" % v for v in decile_medians(m, s)]))
