"""Rebuild Tables 7 and 8 of the paper from the per-window files in data/.

Standard library only. Run:  python table7_table8.py
By default the resampling uses the same draws as the paper's own code (paper_draws.py,
plain Python), so the printed numbers are the paper's. Add --python-draws to draw from
Python's random module instead, with the same seed.

Every number is computed from window means: each window's mean surprisal
(nats per token) over its 255 scored tokens, positions 256 to 510.
"""
import csv
import math
import random
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"
SHAPES_READ = "granite_avg6_shapes_read_windows.csv"   # the read of Table 7's shapes (Tables 7 and 8)
MARGIN_READ = "granite_avg6_margin_read_windows.csv"   # an earlier read at an average of 6: R, F and random (Table 8)

RESAMPLES = 100_000          # resamples of the 102 windows, as in the paper
SEED = 20261128              # the seed named in the read's own record
BARRED_LEVEL = 1 - 0.05 / 15 # the twelve shapes' interval level (15 barred comparisons)


def read_windows(name):
    """Return the window numbers and a dict: column name -> list of window means."""
    with open(DATA / name, newline="") as f:
        rows = list(csv.DictReader(f))
    windows = [int(r["window"]) for r in rows]
    columns = {key: [float(r[key]) for r in rows] for key in rows[0] if key != "window"}
    return windows, columns


def mean(values):
    return math.fsum(values) / len(values)


def differences(arm, reference):
    """Paired by window: the arm's window mean minus the reference's."""
    return [a - b for a, b in zip(arm, reference)]


def windows_lower(diffs):
    """How many windows read lower than the reference."""
    return sum(1 for d in diffs if d < 0)


def percentile(sorted_values, q):
    """Linear interpolation between order statistics (the common default)."""
    h = (len(sorted_values) - 1) * q
    lo = math.floor(h)
    hi = min(lo + 1, len(sorted_values) - 1)
    return sorted_values[lo] + (h - lo) * (sorted_values[hi] - sorted_values[lo])


def resamples(n, paper_draws):
    """RESAMPLES lists of n window positions, drawn with replacement.
    With paper_draws (the default): the same draws as the paper's own code. Otherwise Python's random module."""
    if paper_draws:
        sys.path.insert(0, str(Path(__file__).resolve().parent))   # paper_draws.py sits beside this file
        sys.dont_write_bytecode = True                             # leave this folder unchanged
        from paper_draws import PaperDraws
        draws = PaperDraws(SEED)
        for _ in range(RESAMPLES):
            yield draws.row(n)
    else:
        rng = random.Random(SEED)
        positions = range(n)
        for _ in range(RESAMPLES):
            yield rng.choices(positions, k=n)


def window_intervals(diff_columns, levels, paper_draws):
    """Percentile intervals of the mean difference, resampling whole windows.
    Every column is resampled on the same draws. levels: column name -> level."""
    n = len(next(iter(diff_columns.values())))
    means = {name: [] for name in diff_columns}
    for picks in resamples(n, paper_draws):
        for name, d in diff_columns.items():
            means[name].append(sum(d[i] for i in picks) / n)
    out = {}
    for name, values in means.items():
        values.sort()
        tail = (1 - levels[name]) / 2
        out[name] = (percentile(values, tail), percentile(values, 1 - tail))
    return out


def show(cells):
    print(" | ".join(cells))


SHAPE_ROWS = [  # the paper's label, the column in SHAPES_READ
    ("Hardest 10% 7, easiest 10% 5, rest 6", "shape_hard10_7_easy10_5"),
    ("Hardest quarter 7, easiest quarter 5, rest 6", "shape_hard25_7_easy25_5"),
    ("Thirds at 5, 6 and 7", "shape_thirds_5_6_7"),
    ("Hardest 10% 8, easiest 20% 5, rest 6", "shape_hard10_8_easy20_5"),
    ("Hardest half 7, rest 5", "shape_hard50_7_rest5"),
    ("Fifths at 4 to 8 by difficulty rank", "shape_fifths_4_to_8"),
    ("Hardest quarter 8, easiest quarter 4, rest 6", "shape_hard25_8_easy25_4"),
    ("Reverse: easiest half 7, hardest half 5", "shape_reverse_easy50_7_hard50_5"),
    ("Hardest two thirds 7, rest 4", "shape_hard67_7_rest4"),
    ("Hardest third 8, rest 5", "shape_hard33_8_rest5"),
    ("In proportion to difficulty, 4 to 8", "shape_proportional_4_to_8"),
    ("Hardest half 8, rest 4", "shape_hard50_8_rest4"),
]


def table7(shapes_read, intervals, how):
    plain = shapes_read["plain_6"]
    print("TABLE 7. The twelve shapes against PLAIN (uniform 6), %d windows." % len(plain))
    print("Interval: %d resamples of the windows, seed %d, level 1 - 0.05/15, draws: %s." % (RESAMPLES, SEED, how))
    show(["Shape", "Minus PLAIN", "Barred interval", "Lower in"])
    for label, column in SHAPE_ROWS:
        d = differences(shapes_read[column], plain)
        lo, hi = intervals[column]
        show([label, "%+.4f" % mean(d), "%+.4f to %+.4f" % (lo, hi), "%d of %d" % (windows_lower(d), len(d))])
    print()


def table8(shapes_read, margin_read, intervals, how):
    plain = shapes_read["plain_6"]
    same = sum(1 for a, b in zip(plain, margin_read["plain_6"]) if a == b)
    print("TABLE 8. Every arm at an average of 6 experts per token, %d windows." % len(plain))
    print("PLAIN identical in the two reads in %d of %d windows." % (same, len(plain)))
    random_mean = [mean(three) for three in zip(margin_read["random_7_5_seed1"],
                                                margin_read["random_7_5_seed2"],
                                                margin_read["random_7_5_seed3"])]
    best_shape = min((column for _, column in SHAPE_ROWS), key=lambda column: mean(shapes_read[column]))   # lowest mean of the twelve
    rows = [  # label, reads the answer, window means
        ("Model's own 8, more work", "no", shapes_read["own_8"]),
        ("Uniform 7, more work", "no", shapes_read["uniform_7"]),
        ("PLAIN, uniform 6", "no", plain),
        ("Best split, run for real", "yes", shapes_read["best_split"]),
        ("Gain yardstick, 7 and 5", "yes", shapes_read["gain_7_5"]),
        ("Best difficulty shape of 12", "yes", shapes_read[best_shape]),
        ("Difficulty oracle, 7 and 5", "yes", shapes_read["difficulty_oracle_7_5"]),
        ("Gain yardstick, 8 and 4", "yes", shapes_read["gain_8_4"]),
        ("Abstention form", "no", shapes_read["abstention_form"]),
        ("Review form", "no", shapes_read["review_form"]),
        ("Margin rule R, 7 and 5", "no", margin_read["margin_R_7_5"]),
        ("Random, 7 and 5, 3 seeds", "no", random_mean),
        ("Stand-down form", "no", shapes_read["stand_down_form"]),
        ("Mirror F, 7 and 5", "no", margin_read["mirror_F_7_5"]),
    ]
    room_diffs = differences(shapes_read["best_split"], plain)
    room = -mean(room_diffs)                 # PLAIN minus the best split
    printed_room = round(room, 4)
    show(["Arm", "Reads answer", "Surprisal", "Minus PLAIN", "Lower in", "Share of room"])
    for label, answer, arm in rows:
        d = differences(arm, plain)
        diff = mean(d)
        if label.startswith("PLAIN"):
            show([label, answer, "%.4f" % mean(arm), "0", "", "0"])
            continue
        if label.endswith("more work"):
            share = "more work"
        elif label.startswith("Best split"):
            share = "1"
        elif label.startswith("Gain yardstick, 7"):
            share = "%.3f" % (-diff / room)                       # from unrounded values
        else:
            share = "%.2f" % (-round(diff, 4) / printed_room)      # from the printed differences
        show([label, answer, "%.4f" % mean(arm), "%+.4f" % diff, "%d" % windows_lower(d), share])
    lo, hi = intervals["best_split"]          # an interval of (best split minus PLAIN)
    print("Room (PLAIN minus best split): %.4f, 95%% interval %.4f to %.4f, lower in %d of %d windows; draws: %s."
          % (room, -hi, -lo, windows_lower(room_diffs), len(room_diffs), how))
    print()


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--python-draws"]):
        sys.exit("usage: python table7_table8.py [--python-draws]")
    paper_draws = sys.argv[1:] == []
    how = "the paper's own (paper_draws.py)" if paper_draws else "Python's random module"
    windows_a, shapes_read = read_windows(SHAPES_READ)
    windows_b, margin_read = read_windows(MARGIN_READ)
    assert windows_a == windows_b, "the two files must list the same windows in the same order"
    plain = shapes_read["plain_6"]
    diff_columns = {column: differences(shapes_read[column], plain) for _, column in SHAPE_ROWS}
    levels = {column: BARRED_LEVEL for column in diff_columns}
    diff_columns["best_split"] = differences(shapes_read["best_split"], plain)
    levels["best_split"] = 0.95
    intervals = window_intervals(diff_columns, levels, paper_draws)
    table7(shapes_read, intervals, how)
    table8(shapes_read, margin_read, intervals, how)
