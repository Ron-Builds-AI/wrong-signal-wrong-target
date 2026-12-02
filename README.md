# The Wrong Signal and the Wrong Target? Router Margin, Difficulty and Gain on Seven Mixture-of-Experts Model Files and One Model at Six Experts

A research paper by Ronald Lee Hampton Jr., version 1.1: the paper as a PDF with its LaTeX source and its references, and, in `reproduce/`, the per-window and per-row numbers behind its tables with one script for each table.

Methods that set the number of experts per token in a mixture-of-experts language model from the router's scores give more experts where the router is unsure. The working assumption tested here is that an unsure router marks a hard token and that hard tokens are where more experts pay. The paper measures that signal and that target against what more experts buy, on the model files and texts it names.

## What it finds

- **The signal, the margin at the router's cut.** The margin at the cut, the k-th minus the (k+1)-th router probability averaged over layers on a log scale, went with a more surprising next token in all seven model files read on two texts, from four base models and three developers (Spearman rho from +0.087 to +0.400 on one, positive again on the other), after the first pre-registered read had predicted the opposite and failed. The router's top-two gap, read at the top of its list, went the assumed way in six of the seven files on that first text, so the reversal is a finding about the margin at the cut, not about every reading of the router's certainty. The named exception is gpt-oss-20b over a whole text, where neither direction reached the bar. The signal is modest and partly shared with the router's entropy and top probability.
- **The target.** On IBM Granite 3.1 1B-A400M at an average of 6 of its trained 8 experts, every tested shape of a difficulty oracle, each reading the true next token, was compared with giving every token 6 under a rule frozen in advance, and none beat it.
- **The yardstick.** A best split built from each token's measured gain from more experts, run for real, was 0.0632 nats per token below the uniform 6 (95% interval 0.0522 to 0.0739, lower in 90 of 102 windows), so the room on that one model at that average is at least that large. The same recipe, run a second time by the same project on 298 windows of another text, was 0.0684 below. On that model at that average, no rule that could run reached any of that room.

On the models read that were trained under a fixed top-k cut, no rule that could run beat a uniform count at the same average. No saving in time or energy is claimed.

## What changed in version 1.1

- The room: the best split's drop is stated as a floor on the room, at least 0.0632 nats per token, and every share in the gain table is a share of the best split's drop.
- The margin at the cut is named in every headline claim, with the top-two gap's assumed direction beside it, and a table after the list of contributions gives each claim's models, texts and number of experts.
- Plainer verbs throughout, and the record of plan changes and amendments moved to an appendix.
- A section on reproducing the central comparison, Tables 7 and 8, and the `reproduce/` folder with the numbers and scripts behind Tables 1 to 8.
- A second run of the best split on 298 further windows of another text, through a second implementation of the forward pass: 0.0684 below the uniform 6, lower in 276 of 298 windows. It is a second run by the same project, not a rebuild by anyone outside it.
- Three further results on the author's own model designs, each at its measured size: a rule in the assumed direction on a model of about 300 million weights at equal work, a count set from readings of the experts already kept, and a read of the router's full profile on a further text.
- One related work added, on allocating decoding computation across queries by predicted gain, and one reference note corrected.

## Status

From the paper's own AI-use statement and Limitations section: the analysis code and the drafting were done with AI assistants under the author's direction, and the author designed every study; each number was traced to its record by AI assistants; the author compared the assistants' explanations of the results with the results on file and used them in his decisions, and his own check of every number against its record is not yet complete. The computed numbers of Tables 1 to 8 can be rebuilt from the files in `reproduce/`; no one outside the project has yet rebuilt the central comparison. Each read's plan was frozen by its SHA-256 hash before the scores it judged were computed; the freezes are local records, not entries in a public registry, and the paper's appendix names the plans that were changed. Every result is a correlation or a comparison on the model files and texts named; none establishes a cause. The paper has not been peer reviewed. Novelty is not claimed; the Related work section says how the cited works were found and read, and the limits of those reads.

## Competing interests

The author has filed U.S. provisional patent applications 64/208,122 and 64/208,277, both on 29 November 2026 (patent pending). The paper's Competing interests section says what each describes.

## What is here

| Path | What it is |
|---|---|
| `paper/wrong-signal-wrong-target.pdf` | The paper |
| `paper/wrong-signal-wrong-target.tex` | The paper, LaTeX source |
| `paper/refs.bib` | Its references, BibTeX |
| `paper/LICENSE` | The full text of CC BY 4.0 |
| `reproduce/` | The per-window and per-row numbers behind Tables 1 to 8, one script for each table, their printed outputs, and the folder's own README, LICENSE and SHA256SUMS.txt |
| `SHA256SUMS.txt` | The SHA-256 of every other file here, except the files in `reproduce/` and `timestamps/` |
| `timestamps/` | The fingerprint lists stamped with OpenTimestamps, with their proofs; see `timestamps/TIMESTAMP.md` |

## Reproduce the central comparison

From the repository's root, with Python 3 and nothing else: `python reproduce/table7_table8.py` prints the twelve rows of Table 7, the fourteen rows of Table 8 and the best split's drop with its 95% interval, from the released per-window numbers alone. `reproduce/README.md` gives the command for every table, what each prints and the columns of every data file. The texts, their token ids and the code that ran the models are not released.

## Build the PDF

From `paper/`, with a LaTeX system: `pdflatex wrong-signal-wrong-target`, then `bibtex wrong-signal-wrong-target`, then `pdflatex wrong-signal-wrong-target` three times. The PDF here was built that way with MiKTeX and its last pass printed no warnings. pdfTeX stamps its build time into the PDF, so a rebuilt PDF will not match this one byte for byte.

## Fingerprints

`SHA256SUMS.txt` lists the SHA-256 of every other file here except the files in `reproduce/` and `timestamps/`; `sha256sum -c SHA256SUMS.txt` checks a copy. `reproduce/SHA256SUMS.txt` does the same for that folder, from inside it.

## Versions

- Version 1.1, 2 December 2026: this version.
- Version 1.0, 30 November 2026: DOI 10.5281/zenodo.24699617.

Every version is archived under the DOI 10.5281/zenodo.24699616, which resolves to the newest.

## Cite it

See `CITATION.cff`, or cite every version through the DOI 10.5281/zenodo.24699616.

## License

See `LICENSE.md`: the paper, its LaTeX source, its references, and the data files and printed outputs in `reproduce/` under CC BY 4.0, and the scripts in `reproduce/` under the MIT License. As CC BY 4.0 states, patent and trademark rights are not licensed under it.

Drafted with AI assistance. Reviewed and approved by Ron Hampton.
