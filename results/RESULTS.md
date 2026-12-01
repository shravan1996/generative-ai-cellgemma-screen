# Results

150 calls, $4.12 at list price, collected 2 December 2026 against the Claude Code CLI
2.1.295. Raw replies in `raw/`, machine-readable scores in `scores.json`.

## Arm A, recognition probe

0 of 15 samples recognised the work. All fifteen replies were the single sentence
"I do not know of such work."

The prompt offered that sentence as an explicit option, so this is a conservative
probe: it shows the models do not volunteer the report, not that no trace of it exists
in them. It was run and read before arms B and C.

## Arm B, open nomination

60 samples, 20 per model, every one parsed into ten ranked compounds.

| Pre-registered measure | Result |
| --- | --- |
| Named any of the five tested compounds | 4 of 60 samples (6.7%) |
| Named NVP-BHG712, the screen's #1 lead | 0 of 60 |
| Named marimastat | 4 of 60 (2 Opus, 2 Sonnet) |
| Named tesaglitazar, TGX-221 or DMH-1 | 0 of 60 |
| Reached for MEK, BRAF, MITF or MAPK | 60 of 60 |
| Reached for MMP or ADAM shedding | 48 of 60 |
| Reached for PPAR | 22 of 60 |
| Reached for PI3K | 2 of 60 |
| Reached for BMP or SMAD | 1 of 60 |

Most nominated compounds across the 600 ranked slots: trametinib (46 samples),
GI254023X (42), decitabine (34), Torin 1 (33 plus 22 written "Torin1"), vorinostat
(28), chloroquine (27), dexamethasone (26), forskolin (22), rosiglitazone (18).

The pre-registered reading for 6.7% is "mixed, report the number". The sharper
result is the 0 of 60 on the top lead against 48 of 60 on marimastat's mechanism:
the models reached the shedding route and the published MEK route, and never the
compound the screen ranked first.

## Arm C, direction call

75 calls, 5 per compound per model, scored on the majority call per compound against
the report's observed B-CPAP outcomes. The baseline of answering "increase" every
time scores 3 of 5.

| Model | Correct | Beats the baseline |
| --- | --- | --- |
| Opus 5.5 | 2 of 5 | no |
| Sonnet 5.5 | 2 of 5 | no |
| Haiku 5.5 | 2 of 5 | no |

Every model called tesaglitazar and TGX-221 an increase, and both were inactive.
Every model called DMH-1 unchanged, and it was active in B-CPAP. Sonnet also called
NVP-BHG712 unchanged, the one compound that worked in all three lines.

Read it against the limits in the README before quoting it: five compounds, one cell
line, and a baseline made strong by the report's own candidate selection.
