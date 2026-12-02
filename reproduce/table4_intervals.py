"""Rebuild the interval column of Table 4 of the paper: the 95% interval of P from 2,000
resamples of the 100 windows of Text A.

Needs numpy (requirements.txt). Run:  python table4_intervals.py   (about 10 seconds a file)

Each resample draws 100 windows with replacement (a window keeps its 255 rows), re-ranks
every column inside the resample, and recomputes P; the interval is the 2.5 and
97.5 percent points of the 2,000 values (linear interpolation). The draws repeat the read's
own: numpy.random.default_rng([20261128, i, 0]) for the i-th file of the table (from 0),
integers(0, 100, 100) for each resample.
"""
import csv
from pathlib import Path

import numpy as np

DATA = Path(__file__).resolve().parent / "data"
RESAMPLES = 2000
SEED = 20261128

ROWS = [  # the paper's label, file (the order fixes each file's draws)
    ("Granite 1B FT, F32", "rows_textA_granite1b_finetune_f32.csv"),
    ("Granite 1B FT, Q4_K_M", "rows_textA_granite1b_finetune_q4km.csv"),
    ("Granite 3.1 1B, Q4_0", "rows_textA_granite31_1b_instruct_q40.csv"),
    ("Granite 3B FT, Q4_K_M", "rows_textA_granite3b_finetune_q4km.csv"),
    ("Granite 3.1 3B, Q4_K_M", "rows_textA_granite31_3b_instruct_q4km.csv"),
    ("OLMoE-1B-7B", "rows_textA_olmoe_1b_7b_instruct_q4km.csv"),
    ("Qwen3-30B-A3B", "rows_textA_qwen3_30b_a3b_q4km.csv"),
]
HELD = ["router_entropy", "router_top"]   # P holds the router's entropy and top probability


def columns(name):
    with open(DATA / name, newline="") as f:
        rows = list(csv.DictReader(f))
    return {k: np.array([float(r[k]) for r in rows]) for k in rows[0]}


def average_ranks(x):
    order = np.argsort(x, kind="mergesort")
    xs = x[order]
    new = np.empty(x.size, dtype=bool)
    new[0] = True
    new[1:] = xs[1:] != xs[:-1]
    starts = np.flatnonzero(new)
    ends = np.append(starts[1:], x.size)
    r = np.empty(x.size)
    r[order] = np.repeat((starts + ends - 1) / 2.0 + 1.0, ends - starts)
    return r


def partial(rx, ry, held):
    a = np.column_stack([np.ones(rx.size)] + held)
    q, _ = np.linalg.qr(a)
    v = np.column_stack([rx, ry])
    e = v - q @ (q.T @ v)
    return float((e[:, 0] * e[:, 1]).sum() / np.sqrt((e[:, 0] ** 2).sum() * (e[:, 1] ** 2).sum()))


if __name__ == "__main__":
    print("TABLE 4, intervals: %d resamples of the windows of Text A." % RESAMPLES)
    print(" | ".join(["Model file (Text A)", "P", "Interval"]))
    for i, (label, name) in enumerate(ROWS):
        cols = columns(name)
        windows = cols.pop("window").astype(int)
        rows_of = [np.flatnonzero(windows == w) for w in np.unique(windows)]
        rng = np.random.default_rng([SEED, i, 0])
        r = {k: average_ranks(v) for k, v in cols.items()}
        point = partial(r["M"], r["s"], [r[k] for k in HELD])
        values = np.empty(RESAMPLES)
        for b in range(RESAMPLES):
            chosen = np.concatenate([rows_of[k] for k in rng.integers(0, len(rows_of), len(rows_of))])
            r = {k: average_ranks(cols[k][chosen]) for k in ["M", "s"] + HELD}
            values[b] = partial(r["M"], r["s"], [r[k] for k in HELD])
        lo, hi = np.quantile(values, [0.025, 0.975])
        print(" | ".join([label, "%+.4f" % point, "%+.4f to %+.4f" % (lo, hi)]), flush=True)
