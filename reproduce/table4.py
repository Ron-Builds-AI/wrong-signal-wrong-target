"""Rebuild the point values of Table 4 of the paper (the margin's own part) from data/.

Standard library only. Run:  python table4.py
The interval column needs 2,000 window resamples with re-ranking; that is in
table4_intervals.py (numpy).

P is the partial rank correlation of the margin M with the surprisal s: the Pearson
correlation of the residuals of rank(M) and rank(s) after a least-squares fit on the
ranks of the columns held (average ranks for ties; ranks are centred, so the fit
carries a constant). Columns held:
  P:                  router_entropy and router_top (each the mean over layers)
  Holding H_out:      output_entropy (the entropy of the model's next-token distribution)
  Holding all three:  output_entropy, router_entropy and router_top
"Before any hold" is the plain rank correlation of M with s.
"""
import csv
import math
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"

ROWS = [  # the paper's label, file
    ("Granite 1B FT, F32", "rows_textA_granite1b_finetune_f32.csv"),
    ("Granite 1B FT, Q4_K_M", "rows_textA_granite1b_finetune_q4km.csv"),
    ("Granite 3.1 1B, Q4_0", "rows_textA_granite31_1b_instruct_q40.csv"),
    ("Granite 3B FT, Q4_K_M", "rows_textA_granite3b_finetune_q4km.csv"),
    ("Granite 3.1 3B, Q4_K_M", "rows_textA_granite31_3b_instruct_q4km.csv"),
    ("OLMoE-1B-7B", "rows_textA_olmoe_1b_7b_instruct_q4km.csv"),
    ("Qwen3-30B-A3B", "rows_textA_qwen3_30b_a3b_q4km.csv"),
]
HOLDS = {
    "P": ["router_entropy", "router_top"],
    "Holding H_out": ["output_entropy"],
    "Holding all three": ["output_entropy", "router_entropy", "router_top"],
}


def columns(name):
    with open(DATA / name, newline="") as f:
        rows = list(csv.DictReader(f))
    return {k: [float(r[k]) for r in rows] for k in rows[0] if k != "window"}


def centred_ranks(values):
    """Average ranks (ties share the mean of their ranks), minus their mean."""
    order = sorted(range(len(values)), key=values.__getitem__)
    ranks = [0.0] * len(values)
    i = 0
    while i < len(order):
        j = i
        while j + 1 < len(order) and values[order[j + 1]] == values[order[i]]:
            j += 1
        for k in range(i, j + 1):
            ranks[order[k]] = (i + j) / 2 + 1
        i = j + 1
    centre = (len(values) + 1) / 2
    return [r - centre for r in ranks]


def dot(a, b):
    return math.fsum(x * y for x, y in zip(a, b))


def residuals(y, predictors):
    """y minus its least-squares fit on the predictors (normal equations, Gaussian elimination)."""
    p = len(predictors)
    a = [[dot(predictors[i], predictors[j]) for j in range(p)] + [dot(predictors[i], y)] for i in range(p)]
    for c in range(p):
        pivot = max(range(c, p), key=lambda r: abs(a[r][c]))
        a[c], a[pivot] = a[pivot], a[c]
        for r in range(p):
            if r != c:
                f = a[r][c] / a[c][c]
                a[r] = [x - f * z for x, z in zip(a[r], a[c])]
    beta = [a[i][p] / a[i][i] for i in range(p)]
    return [v - math.fsum(b * z[k] for b, z in zip(beta, predictors)) for k, v in enumerate(y)]


def partial_rank_correlation(ranks, held):
    ex = residuals(ranks["M"], [ranks[h] for h in held])
    ey = residuals(ranks["s"], [ranks[h] for h in held])
    return dot(ex, ey) / math.sqrt(dot(ex, ex) * dot(ey, ey))


if __name__ == "__main__":
    print("TABLE 4. The margin's own part, Text A, point values.")
    print(" | ".join(["Model file (Text A)", "P", "Holding H_out", "Holding all three", "Before any hold"]))
    for label, name in ROWS:
        cols = columns(name)
        ranks = {k: centred_ranks(v) for k, v in cols.items()}
        values = [partial_rank_correlation(ranks, held) for held in HOLDS.values()]
        before = dot(ranks["M"], ranks["s"]) / math.sqrt(dot(ranks["M"], ranks["M"]) * dot(ranks["s"], ranks["s"]))
        print(" | ".join([label] + ["%+.4f" % v for v in values] + ["%+.4f" % before]))
