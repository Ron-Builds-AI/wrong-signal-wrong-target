"""Rebuild Table 2 of the paper (the pre-registered reads of the margin) from data/.

Standard library only. Run:  python table2.py

rho:    Spearman's rank correlation of the margin M with the next-token surprisal s
        over the rows (average ranks for ties).
AUROC:  of +M for telling the top half of s from the bottom half (rows above the median
        of s are the top half; rows at the median go to the bottom half).
Within: the within-token statistic: for each input token with at least 20 rows, Spearman's
        rho across that token's rows, combined as the mean of Fisher z weighted by n - 3.
        The per-token correlations and row counts are in data/within_token_groups.csv
        (the token ids themselves are not released).
"""
import csv
import math
import statistics
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"

ROWS = [  # read, label, text, file, margin column, key in within_token_groups.csv
    ("A3", "Granite 1B FT, F32", "R", "rows_textR_granite1b_finetune_f32.csv", "M", "granite1b_finetune_f32"),
    ("A3b", "Granite 1B FT, F32", "A", "rows_textA_granite1b_finetune_f32.csv", "M", "granite1b_finetune_f32"),
    ("A3b", "Granite 1B FT, F32", "S", "rows_textS_granite1b_finetune_f32.csv", "M", "granite1b_finetune_f32"),
    ("A3c", "Granite 1B FT, Q4_K_M", "A", "rows_textA_granite1b_finetune_q4km.csv", "M", "granite1b_finetune_q4km"),
    ("A3c", "Granite 3.1 1B, Q4_0", "A", "rows_textA_granite31_1b_instruct_q40.csv", "M", "granite31_1b_instruct_q40"),
    ("A3c", "Granite 3B FT, Q4_K_M", "A", "rows_textA_granite3b_finetune_q4km.csv", "M", "granite3b_finetune_q4km"),
    ("A3c", "Granite 3.1 3B, Q4_K_M", "A", "rows_textA_granite31_3b_instruct_q4km.csv", "M", "granite31_3b_instruct_q4km"),
    ("A3d", "OLMoE-1B-7B", "A", "rows_textA_olmoe_1b_7b_instruct_q4km.csv", "M", "olmoe_1b_7b_instruct_q4km"),
    ("A3e", "Qwen3-30B-A3B", "A", "rows_textA_qwen3_30b_a3b_q4km.csv", "M", "qwen3_30b_a3b_q4km"),
    ("A3f", "gpt-oss-20b, form 1", "A", "rows_textA_gptoss_20b_mxfp4.csv", "M_form1", "gptoss_20b_mxfp4_form1"),
    ("A3f", "gpt-oss-20b, form 2", "A", "rows_textA_gptoss_20b_mxfp4.csv", "M_form2", "gptoss_20b_mxfp4_form2"),
]


def columns(name, *keys):
    with open(DATA / name, newline="") as f:
        rows = list(csv.DictReader(f))
    return [[float(r[k]) for r in rows] for k in keys]


def average_ranks(values):
    """Ranks 1..n; tied values share the mean of their ranks."""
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
    return ranks


def pearson(a, b):
    ma, mb = math.fsum(a) / len(a), math.fsum(b) / len(b)
    sab = math.fsum((x - ma) * (y - mb) for x, y in zip(a, b))
    saa = math.fsum((x - ma) ** 2 for x in a)
    sbb = math.fsum((y - mb) ** 2 for y in b)
    return sab / math.sqrt(saa * sbb)


def spearman(a, b):
    return pearson(average_ranks(a), average_ranks(b))


def auroc_top_half(m, s):
    median = statistics.median(s)
    top = [x > median for x in s]
    ranks = average_ranks(m)
    n1 = sum(top)
    n0 = len(s) - n1
    rank_sum = math.fsum(r for r, t in zip(ranks, top) if t)
    return (rank_sum - n1 * (n1 + 1) / 2) / (n1 * n0)


def within_token(text, key):
    with open(DATA / "within_token_groups.csv", newline="") as f:
        groups = [(int(r["rows"]), float(r["rho"])) for r in csv.DictReader(f)
                  if r["text"] == "text" + text and r["file"] == key]
    weights = [n - 3 for n, _ in groups]
    z = [math.atanh(min(max(rho, -1 + 1e-15), 1 - 1e-15)) for _, rho in groups]
    return math.fsum(w * zz for w, zz in zip(weights, z)) / math.fsum(weights)


if __name__ == "__main__":
    print("TABLE 2. The reads of the margin.")
    print(" | ".join(["Read", "Model file", "Text", "Rows", "rho(M,s)", "AUROC", "Within"]))
    for read, label, text, name, mcol, key in ROWS:
        s, m = columns(name, "s", mcol)
        w = within_token(text, key)
        print(" | ".join([read, label, text, "{:,}".format(len(s)), "%+.4f" % spearman(m, s),
                          "%.4f" % auroc_top_half(m, s), "%+.4f" % w]))
