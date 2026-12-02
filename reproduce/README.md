# The numbers behind the tables

The paper: *The Wrong Signal and the Wrong Target? Router Margin, Difficulty and Gain on Seven Mixture-of-Experts Model Files and One Model at Six Experts*, version 1.0, 30 November 2026.

This folder holds the per-window and per-row numbers behind the eight tables of the paper, and one script per table that rebuilds the table's printed numbers from those numbers alone. The scripts read only the files in `data/`.

## What is here

| Path | What it is |
|---|---|
| `table1.py` | Table 1, the perplexity column |
| `table2.py` | Table 2: rows, rho, AUROC and the within-token statistic of each read |
| `table3.py` | Table 3: median surprisal by decile of M |
| `table4.py` | Table 4: the partial rank correlations (point values) and the plain rank correlations of the caption |
| `table4_intervals.py` | Table 4: the interval column (needs numpy) |
| `table5.py` | Table 5, with the bar R against F of its caption |
| `table6.py` | Table 6, with the test's two sign tests |
| `table7_table8.py` | Tables 7 and 8, with the room's interval |
| `paper_draws.py` | Used by `table5.py` and `table7_table8.py` by default: the same random draws as the code that made the paper's numbers, in plain Python |
| `data/` | The numbers the scripts read; see "The data files" |
| `outputs/` | What each script printed on 30 November 2026 |
| `requirements.txt` | numpy, for `table4_intervals.py` only |
| `LICENSE` | The licenses: the MIT License for the scripts, CC BY 4.0 for the data files and the printed outputs |
| `SHA256SUMS.txt` | The SHA-256 of every other file in this folder |

## Run

Every script except `table4_intervals.py` uses Python's standard library only. Each finds `data/` beside itself, so it runs from any folder. Each prints its table, one row per line, the cells separated by ` | `, in the paper's row order.

| Command | Prints | Time on the machine used |
|---|---|---|
| `python table1.py` | the perplexity of each of the eight model files on Text A | under 1 second |
| `python table2.py` | the eleven rows of Table 2 | about 1 second |
| `python table3.py` | the ten rows of Table 3 | under 1 second |
| `python table4.py` | P, holding H_out, holding all three, and the plain rank correlation, for the seven files | about 1 second |
| `python table4_intervals.py` | P and its interval from resamples of the windows | about 1.5 minutes |
| `python table5.py` | the six rows of Table 5 and the bar R against F | about 8 seconds |
| `python table6.py` | the four rows of Table 6 and the sign tests R-6 against F-6 and R-6 against Stock-6 | under 1 second |
| `python table7_table8.py` | the twelve rows of Table 7, the fourteen rows of Table 8, and the room with its 95% interval | about 6 seconds |
| `python table5.py --python-draws` | Table 5 with Python's own random draws (see below) | about 8 seconds |
| `python table7_table8.py --python-draws` | Tables 7 and 8 with Python's own random draws (see below) | about 4 seconds |

`table5.py` and `table7_table8.py` draw random numbers for their sign flips and resampling. By default they draw them as the code that made the paper's numbers did (numpy's default generator with the seed named in each script, repeated in plain Python by `paper_draws.py`), so their printed numbers are the paper's. With `--python-draws` the draws come from Python's `random` module with the same seed. The two kinds of draw give the same point values and counts. The interval ends of Table 7, and the two p values of Table 5 above the smallest possible p, can differ between them in the last printed digit; in the runs of 30 November 2026 they differed by up to 5 units there. The room's interval printed the same both ways. The files in `outputs/` whose names end in `_python_draws` were made with `--python-draws`.

The scripts were run with Python 3.14.5 on Windows 11, the standard-library scripts in a new virtual environment with no packages installed, and `table4_intervals.py` with numpy 2.5.2.

## The data files

Every file is CSV with a header line. Numbers are written in Python's shortest form that reads back to the same 64-bit value. Surprisal is in nats per token. A window is 512 tokens; its scored tokens are positions 256 to 510.

**`granite_avg6_shapes_read_windows.csv`** (Tables 7 and 8). IBM Granite 3.1 1B-A400M instruct, Text A's 102 held-out windows, one row per window. `window` is the window's number in Text A (0 to 136; the numbers that divide by 4 are the calibration windows and are absent). Every other column is one arm's mean surprisal over the window's 255 scored tokens:

- `plain_6`: PLAIN, 6 experts for every token
- `own_8`: the model's own 8 experts
- `uniform_7`: 7 experts for every token
- `best_split`: the best split, run for real
- `gain_7_5`, `gain_8_4`: the gain yardstick at 7 and 5 and at 8 and 4
- `difficulty_oracle_7_5`: the difficulty oracle at 7 and 5
- `stand_down_form`, `abstention_form`, `review_form`: the three need forms of Table 8
- the shapes of Table 7, by the experts each gives by the difficulty of the true next token: `shape_hard10_7_easy10_5` (hardest 10% 7, easiest 10% 5, rest 6), `shape_hard25_7_easy25_5` (hardest quarter 7, easiest quarter 5, rest 6), `shape_thirds_5_6_7`, `shape_hard10_8_easy20_5` (hardest 10% 8, easiest 20% 5, rest 6), `shape_hard50_7_rest5`, `shape_fifths_4_to_8`, `shape_hard25_8_easy25_4` (hardest quarter 8, easiest quarter 4, rest 6), `shape_reverse_easy50_7_hard50_5`, `shape_hard67_7_rest4`, `shape_hard33_8_rest5`, `shape_proportional_4_to_8`, `shape_hard50_8_rest4`

**`granite_avg6_margin_read_windows.csv`** (Table 8). The same model and windows, from an earlier read at an average of 6. `plain_6`, `own_8`, `uniform_7`, `difficulty_oracle_7_5`, `gain_7_5` and `gain_8_4` as above; they equal the columns of the same names in the file above in every window. `margin_R_7_5` and `mirror_F_7_5`: the margin rule R and its mirror F at 7 and 5. `random_7_5_seed1`, `random_7_5_seed2`, `random_7_5_seed3`: random allocation at 7 and 5, three seeds; Table 8's random row is their mean in each window.

**`qwen3_avg8_race_windows.csv`** (Table 5). Qwen3-30B-A3B, the race's 90 scoring windows of Text A, one row per window. `window` is the window's number (0 to 119; the numbers that divide by 4 are the calibration windows and are absent). Each other column is one rule's mean surprisal over the window's scored tokens: `stock_8` (Stock, 8 experts), `R_6_10`, `F_6_10` (6 and 10), `R_4_12`, `F_4_12` (4 and 12), `top_p_4_to_12` (the top-p stand-in).

**`qwen3_avg6_spend_less_windows.csv`** (Table 6). The same model and windows: `stock_8`, `stock_6`, `R_6`, `F_6`, the arms of the spend-less test.

**`rows_textA_<model file>.csv`**, seven files (Tables 1 to 4): `granite1b_finetune_f32`, `granite1b_finetune_q4km`, `granite31_1b_instruct_q40`, `granite3b_finetune_q4km`, `granite31_3b_instruct_q4km`, `olmoe_1b_7b_instruct_q4km`, `qwen3_30b_a3b_q4km`. One row per scored token of Text A: 100 windows of 255 scored tokens, window by window. Columns:

- `window`: 0 to 99
- `s`: the next-token surprisal
- `M`: the margin at the router's cut, as the paper defines it: the mean over layers of log10 of the k-th minus the (k+1)-th router probability, plus 10^-9
- `router_entropy`: the entropy of the router's probabilities over all experts (natural log), mean over layers
- `router_top`: log10 of the router's largest probability, mean over layers
- `output_entropy`: the entropy of the model's next-token distribution

**`rows_textR_granite1b_finetune_f32.csv`** and **`rows_textS_granite1b_finetune_f32.csv`** (Tables 2 and 3). The author's Granite 1B fine-tune at full precision on Text R (windows 0 to 99) and Text S (windows 0 to 92), 255 scored tokens a window: `window`, `s`, `M`.

**`rows_textA_gptoss_20b_mxfp4.csv`** (Tables 1 to 3). gpt-oss-20b on the same rows of Text A: `window`, `s`, and the two forms of its margin: `M_form1`, from the softmax over all 32 router logits, the mean over layers of log10 of the 4th minus the 5th probability plus 10^-9; `M_form2`, the raw logit gap between the 4th and 5th scores, mean over layers.

**`within_token_groups.csv`** (Table 2's within-token statistic). One line for each input token with at least 20 scored rows in a file and text: `text`, `file` (as the row files' names; gpt-oss's two forms as `gptoss_20b_mxfp4_form1` and `_form2`), `rows` (that token's number of rows) and `rho` (Spearman's rho of M with s over those rows). The token ids are not included.

The texts themselves and their token ids are not included.

## Fingerprints

`SHA256SUMS.txt` lists the SHA-256 of every other file in this folder; from this folder, `sha256sum -c SHA256SUMS.txt` checks a copy.

## License

See `LICENSE`: the scripts and `requirements.txt` are under the MIT License; the data files, the printed outputs, this README and `SHA256SUMS.txt` are under CC BY 4.0, whose full text is in `../paper/LICENSE`.

Drafted with AI assistance. Reviewed and approved by Ron Hampton.
