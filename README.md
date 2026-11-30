# The Wrong Signal and the Wrong Target? Router Margin, Difficulty and Gain on Seven Mixture-of-Experts Model Files and One Model at Six Experts

A research paper by Ronald Lee Hampton Jr., version 1.0: the paper alone, as a PDF with its LaTeX source and its references.

Methods that set the number of experts per token in a mixture-of-experts language model from the router's scores give more experts where the router is unsure. The working assumption tested here is that an unsure router marks a hard token and that hard tokens are where more experts pay. The paper measures that signal and that target against what more experts buy, on the model files and texts it names.

## What it finds

- **The signal.** The margin at the router's cut, the k-th minus the (k+1)-th router probability averaged over layers on a log scale, went with a more surprising next token in all seven model files read on two texts, from four base models and three developers (Spearman rho from +0.087 to +0.400 on one, positive again on the other), after the first pre-registered read had predicted the opposite and failed. The named exception is gpt-oss-20b over a whole text, where neither direction reached the bar. The signal is modest and partly shared with the router's entropy and top probability.
- **The target.** On IBM Granite 3.1 1B-A400M at an average of 6 of its trained 8 experts, twelve shapes of a difficulty oracle, each reading the true next token, were barred against giving every token 6, and none beat it.
- **The yardstick.** A best split built from each token's measured gain from more experts, run for real, read 0.0632 nats per token below the uniform 6 (95% interval 0.0522 to 0.0739), the room on that one model so far. On that model at that average, no rule that could run reached any of the room.

On the models read that were trained under a fixed top-k cut, no rule that could run beat a uniform count at the same average. No saving in time or energy is claimed.

## Status

From the paper's own AI-use statement and Limitations section: the analysis code and the drafting were done with AI assistants under the author's direction, and the author designed every study; each number was traced to its record by AI assistants; the author compared the assistants' explanations of the results with the results on file and used them in his decisions, and his own check of every number against its record is not yet complete. Some reads have had their numbers rebuilt or traced by a second reader and some have not; the Limitations section names which. Each read's plan was frozen by its SHA-256 hash before the scores it judged were computed; the freezes are local records, not entries in a public registry, and the paper names the plans that were changed. Every result is a correlation or a comparison on the model files and texts named; none establishes a cause. The paper has not been peer reviewed. Novelty is not claimed; the Related work section says how the cited works were found and read, and the limits of those reads.

## Competing interests

The author has filed U.S. provisional patent applications 64/208,122 and 64/208,277, both on 29 November 2026 (patent pending). The paper's Competing interests section says what each describes.

## What is here

| Path | What it is |
|---|---|
| `paper/wrong-signal-wrong-target.pdf` | The paper |
| `paper/wrong-signal-wrong-target.tex` | The paper, LaTeX source |
| `paper/refs.bib` | Its references, BibTeX |
| `paper/LICENSE` | The full text of CC BY 4.0 |
| `SHA256SUMS.txt` | The SHA-256 of every other file here, except the files in `timestamps/` |
| `timestamps/` | The fingerprint list stamped with OpenTimestamps, with its proof; see `timestamps/TIMESTAMP.md` |

## Build the PDF

From `paper/`, with a LaTeX system: `pdflatex wrong-signal-wrong-target`, then `bibtex wrong-signal-wrong-target`, then `pdflatex wrong-signal-wrong-target` twice. The PDF here was built that way with MiKTeX and printed no warnings. pdfTeX stamps its build time into the PDF, so a rebuilt PDF will not match this one byte for byte.

## Data and code

This version is the paper alone. The scripts and the per-window data behind its numbers follow in a later version.

## Fingerprints

`SHA256SUMS.txt` lists the SHA-256 of every other file here except the files in `timestamps/`; `sha256sum -c SHA256SUMS.txt` checks a copy.

## Cite it

See `CITATION.cff`.

## License

See `LICENSE.md`: the paper, its LaTeX source and its references under CC BY 4.0. As that license states, patent and trademark rights are not licensed under it.

Drafted with AI assistance. Reviewed and approved by Ron Hampton.
