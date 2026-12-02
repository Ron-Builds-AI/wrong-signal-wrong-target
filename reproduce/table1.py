"""Rebuild the perplexity column of Table 1 of the paper from the per-row files in data/.

Standard library only. Run:  python table1.py

Perplexity here is exp(mean surprisal) over the 25,500 scored rows of Text A for each model
file (100 windows, positions 256 to 510). The paper prints llama.cpp's own estimate on the
same rows; the reads required the two to agree to a relative 1e-4.
The other columns of Table 1 (layers, experts, format) are read from each model file's
header and are not rebuilt here.
"""
import csv
import math
from pathlib import Path

DATA = Path(__file__).resolve().parent / "data"

ROWS = [  # the paper's label, file
    ("Granite 1B, author's fine-tune, F32", "rows_textA_granite1b_finetune_f32.csv"),
    ("Granite 1B, author's fine-tune, Q4_K_M", "rows_textA_granite1b_finetune_q4km.csv"),
    ("Granite 3.1 1B-A400M instruct, Q4_0", "rows_textA_granite31_1b_instruct_q40.csv"),
    ("Granite 3B, author's fine-tune, Q4_K_M", "rows_textA_granite3b_finetune_q4km.csv"),
    ("Granite 3.1 3B-A800M instruct, Q4_K_M", "rows_textA_granite31_3b_instruct_q4km.csv"),
    ("OLMoE-1B-7B-0924 instruct, Q4_K_M", "rows_textA_olmoe_1b_7b_instruct_q4km.csv"),
    ("Qwen3-30B-A3B, Q4_K_M", "rows_textA_qwen3_30b_a3b_q4km.csv"),
    ("gpt-oss-20b, MXFP4", "rows_textA_gptoss_20b_mxfp4.csv"),
]


def surprisal(name):
    with open(DATA / name, newline="") as f:
        return [float(r["s"]) for r in csv.DictReader(f)]


if __name__ == "__main__":
    print("TABLE 1, the perplexity column (exp of the mean surprisal over the scored rows of Text A).")
    print(" | ".join(["Model file", "Rows", "Perplexity"]))
    for label, name in ROWS:
        s = surprisal(name)
        p = math.exp(math.fsum(s) / len(s))
        print(" | ".join([label, "{:,}".format(len(s)), "%.3f" % p if p > 10 else "%.4f" % p]))
