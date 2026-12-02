"""Rebuild Table 5 of the paper (the Qwen3-30B-A3B race at an average of 8 experts per token)
from data/qwen3_avg8_race_windows.csv.

Standard library only. Run:  python table5.py
By default the sign flips are drawn as the race's own code drew them (paper_draws.py,
plain Python), so the printed numbers are the paper's. Add --python-draws to draw them
from Python's random module instead, with the same seed.

Each value in the file is one window's mean surprisal (nats per token) over its
255 scored tokens, positions 256 to 510; 90 windows.
"""
import csv
import math
import random
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data" / "qwen3_avg8_race_windows.csv"
FLIPS = 100_000
SEED = 20261114              # the seed named in the race's own plan
BLOCK = 20_000               # the race drew its flips in blocks of 20,000


def read_windows():
    with open(DATA, newline="") as f:
        rows = list(csv.DictReader(f))
    return {key: [float(r[key]) for r in rows] for key in rows[0] if key != "window"}


def mean(values):
    return math.fsum(values) / len(values)


def sign_flips(n, paper_draws):
    """FLIPS lists of n signs (+1 or -1). With paper_draws (the default): the race's own draws.
    Otherwise Python's random module."""
    if paper_draws:
        sys.path.insert(0, str(Path(__file__).resolve().parent))   # paper_draws.py sits beside this file
        sys.dont_write_bytecode = True                             # leave this folder unchanged
        from paper_draws import PaperDraws
        draws = PaperDraws(SEED)
        for _ in range(FLIPS // BLOCK):
            bits = draws.sign_bits(BLOCK * n)
            for row in range(BLOCK):
                yield [2 * b - 1 for b in bits[row * n:(row + 1) * n]]
    else:
        rng = random.Random(SEED)
        for _ in range(FLIPS):
            yield [rng.choice((-1, 1)) for _ in range(n)]


def flip_p(diffs, paper_draws):
    """Two-sided p of the mean difference: each window's difference keeps its size and takes a
    random sign; p = (1 + flips whose |mean| reaches the observed |mean|) / (FLIPS + 1)."""
    n = len(diffs)
    observed = abs(mean(diffs))
    reach = 0
    for signs in sign_flips(n, paper_draws):
        if abs(sum(s * d for s, d in zip(signs, diffs)) / n) >= observed - 1e-15:
            reach += 1
    return (1 + reach) / (FLIPS + 1)


def show_p(p):
    return "%.5f" % p if p < 0.0001 else "%.4f" % p


if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["--python-draws"]):
        sys.exit("usage: python table5.py [--python-draws]")
    paper_draws = sys.argv[1:] == []
    arms = read_windows()
    stock = arms["stock_8"]
    rows = [("Stock (8)", "stock_8"), ("R (6 and 10)*", "R_6_10"), ("F (6 and 10)*", "F_6_10"),
            ("R (4 and 12)", "R_4_12"), ("Top-p stand-in (4 to 12)*", "top_p_4_to_12"), ("F (4 and 12)", "F_4_12")]
    print("TABLE 5. %d windows; sign flips: %d, seed %d, draws: %s." % (
        len(stock), FLIPS, SEED, "the race's own (paper_draws.py)" if paper_draws else "Python's random module"))
    print(" | ".join(["Rule (floor and ceiling)", "Perplexity", "Minus Stock", "Below Stock", "p"]))
    for label, column in rows:
        perplexity = "%.4f" % math.exp(mean(arms[column]))
        if column == "stock_8":
            print(" | ".join([label, perplexity, "", "", ""]))
            continue
        d = [a - b for a, b in zip(arms[column], stock)]
        below = sum(1 for x in d if x < 0)
        print(" | ".join([label, perplexity, "%+.4f" % mean(d), "%d of %d" % (below, len(d)), show_p(flip_p(d, paper_draws))]))
    d = [a - b for a, b in zip(arms["R_4_12"], arms["F_4_12"])]
    print("R against F (4 and 12): R lower by %.4f nats per token, in %d of %d windows, p = %s." % (
        -mean(d), sum(1 for x in d if x < 0), len(d), show_p(flip_p(d, paper_draws))))
