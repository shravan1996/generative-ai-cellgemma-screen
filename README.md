# generative-ai-cellgemma-screen

Trial repository for the article "The average that beat seven models" on
[shravanpendem.com](https://shravanpendem.com).

On 1 December 2026 Google DeepMind released [CellGemma](https://blog.google/innovation-and-ai/models-and-research/google-deepmind/cellgemma/),
an open model that predicts how cells respond to drugs, gene edits and cytokines. Its
[technical report](https://storage.googleapis.com/deepmind-media/gemma/cellgemma-report.pdf)
describes a virtual screen over 19,880 genes and 15,000 compounds that nominated
candidates to raise surface GPNMB on three thyroid carcinoma lines, five of which were
tested in the lab with University of Pennsylvania collaborators.

This repository does not re-run CellGemma, which needs a GPU and the model weights.
It asks a cheaper question that a reader can repeat in ten minutes: **what did the
screen produce that a general-purpose chatbot does not already say about the same
biology?**

Everything scored was fixed in [PREREGISTRATION.md](PREREGISTRATION.md) before the
first call. The hashes of that file and of the prompts are in
[results/prereg-hashes.txt](results/prereg-hashes.txt).

## What it runs

Three arms, 150 calls to the Claude CLI across Opus 5.5, Sonnet 5.5 and Haiku 5.5,
$4.12 at list price.

| Arm | Calls | Question |
| --- | --- | --- |
| A | 15 | Does the model already know this report? Run first; recognition would void the design. |
| B | 60 | Ranked ten compounds to raise surface GPNMB, with no compound list shown. |
| C | 75 | For each of the five tested compounds: increase, decrease or unchanged? |

## Results

- Arm A: 0 of 15 samples recognised the work.
- Arm B: no sample named NVP-BHG712, the screen's top lead. 4 of 60 named marimastat.
  Every sample reached for MEK, BRAF or MITF, the route the report itself cites as
  prior art, and 48 of 60 reached for the ADAM or MMP shedding route.
- Arm C: every model scored 2 of 5 against the report's observed outcomes, below the
  3 of 5 scored by answering "increase" every time.

Full numbers in [results/scores.json](results/scores.json) and
[results/RESULTS.md](results/RESULTS.md). Every raw reply is in `raw/`.

## Run it yourself

Needs Python 3.9+ (standard library only) and the Claude Code CLI on your PATH.

```bash
python3 -m unittest discover -s tests -t .
python3 prompts.py                      # print every prompt and the request counts
python3 collect.py --arms A --workers 6  # the recognition probe, read it first
python3 collect.py --arms BC --workers 8
python3 score.py
```

`collect.py` is resumable: a request id that already has an ok record is skipped, so
the run can be stopped and restarted.

## Limits worth knowing before you quote this

- Five compounds and three models is a small trial. It bounds nothing about CellGemma's
  accuracy; it bounds what a chatbot adds to the same question.
- Arm C is scored against B-CPAP, the most responsive of the three lines, and the
  report's "no discernible effect" is specific to the concentrations it tested.
- The "always increase" baseline is strong partly because the report selected
  candidates it already believed in, so three of five were active. A screen with a
  realistic hit rate would make that baseline weaker and the models look better.
- The models were asked for catalogue compounds, not for the report's ranking method,
  so this is not a like-for-like reproduction of the screen.

## Licence

MIT for the code. The raw replies are model output, recorded as returned.
