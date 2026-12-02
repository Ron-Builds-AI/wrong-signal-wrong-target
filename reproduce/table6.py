"""Rebuild Table 6 of the paper (the spend-less test on Qwen3-30B-A3B at an average of 6
experts per token) from data/qwen3_avg6_spend_less_windows.csv, and the test's two bars.

Standard library only. Run:  python table6.py

Each value in the file is one window's mean surprisal (nats per token) over its
255 scored tokens, positions 256 to 510; the race's 90 windows.
"""
import csv
import math
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data" / "qwen3_avg6_spend_less_windows.csv"


def read_windows():
    with open(DATA, newline="") as f:
        rows = list(csv.DictReader(f))
    return {key: [float(r[key]) for r in rows] for key in rows[0] if key != "window"}


def mean(values):
    return math.fsum(values) / len(values)


def sign_test_p(lower, higher):
    """Exact two-sided sign test over windows (ties dropped)."""
    m, k = lower + higher, min(lower, higher)
    return min(1.0, 2 * sum(math.comb(m, i) for i in range(k + 1)) / 2 ** m)


def two_digits(p):
    """p with two significant digits, written out in full."""
    return "%.*f" % (max(0, 1 - math.floor(math.log10(p))), p)


if __name__ == "__main__":
    arms = read_windows()
    stock8 = mean(arms["stock_8"])
    print("TABLE 6. %d windows." % len(arms["stock_8"]))
    print(" | ".join(["Arm", "Mean surprisal (nats per token)", "Perplexity", "Cost against Stock-8"]))
    for label, column in (("Stock-8", "stock_8"), ("Stock-6", "stock_6"), ("R-6", "R_6"), ("F-6", "F_6")):
        m = mean(arms[column])
        cost = "" if column == "stock_8" else "%+.4f" % (m - stock8)
        print(" | ".join([label, "%.4f" % m, "%.2f" % math.exp(m), cost]))
    print()
    for first, second in (("R_6", "F_6"), ("R_6", "stock_6")):
        d = [a - b for a, b in zip(arms[first], arms[second])]
        lower, higher = sum(1 for x in d if x < 0), sum(1 for x in d if x > 0)
        print("%s against %s: %+.4f nats per token, lower in %d of %d windows, higher in %d, exact sign test p = %s." % (
            first.replace("_", "-"), second.replace("_", "-").replace("stock", "Stock"), mean(d), lower, len(d), higher,
            two_digits(sign_test_p(lower, higher))))
