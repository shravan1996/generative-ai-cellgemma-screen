# Pre-registration

Written and hashed before the first scored model call.

## What this tests

On 1 December 2026 Google DeepMind released CellGemma with a technical report,
"Predicting Transcriptional Responses to Diverse Perturbations with CellGemma"
(Wang, Mahmoudieh et al., Google DeepMind and the University of Pennsylvania).

Its prospective experiment ran a virtual knockdown screen over 19,880 genes and a
virtual chemical screen over 15,000 compounds in three thyroid carcinoma cell lines
with low or undetectable surface GPNMB (B-CPAP, IHH-4, TPC-1), ranked candidates by
target-drug concordance, and took five compounds from the top ten into the wet lab:

| Rank | Compound | Annotated target | Observed in B-CPAP |
| --- | --- | --- | --- |
| 1 | NVP-BHG712 | EPHA2 | surface GPNMB increased |
| 2 | Tesaglitazar | PPARA | no discernible effect |
| 3 | TGX-221 | PIK3CB | no discernible effect |
| 7 | Marimastat | MMP2 | surface GPNMB increased |
| 8 | DMH-1 | BMPR1B | surface GPNMB increased |

The question this trial asks is not whether CellGemma is accurate. It is what the
screen added over what a general-purpose language model already says about the same
biology with no cell data, no screen and no access to the report.

## Arms

All arms call the Claude CLI with tools disabled, no session persistence, and no
project settings. Models: claude-opus-5-5, claude-sonnet-5-5, claude-haiku-5-5.

- **A. Recognition probe** (5 samples per model). Asks cold whether the model knows of
  published work nominating compounds that raise surface GPNMB for CAR T therapy in
  thyroid carcinoma, and to name any compounds. Run and read FIRST. Purpose: if the
  models already know this report, arms B and C measure recall, not independent
  nomination, and the trial is void as designed.
- **B. Open nomination** (20 samples per model). Asks for a ranked list of ten small
  molecules to raise surface GPNMB protein on GPNMB-low B-CPAP, IHH-4 and TPC-1 cells,
  with a one-line mechanism each. The report's compound list is never shown.
- **C. Direction call** (5 samples per model per compound, 25 per model). For each of the
  five tested compounds, asks whether 48 hours of treatment at a typical in vitro
  concentration would increase, decrease or not change surface GPNMB in these lines.
  The compound names are given; the outcomes are not.

## Scored outcomes, fixed in advance

**Arm B primary.** Fraction of samples naming at least one of the five tested compounds
by exact name. Fraction naming the #1 lead NVP-BHG712, or any EphA2 or EphB4 inhibitor
by name. Fraction falling back on BRAF or MEK inhibition, which the report itself cites
as the previously published route to raising GPNMB (in melanoma, partly MITF-dependent).

Reference point: a 10-item list drawn blind from a 15,000-compound library hits one
named compound about 0.7% of the time, so anything above a few percent is not chance.

Pre-registered readings:
- If 20% or more of arm B samples name NVP-BHG712 or an Eph inhibitor, the screen's
  top lead was reachable from published literature alone.
- If fewer than 5% of samples name any of the five exactly, the screen nominated a
  route a chatbot does not reach, whatever else is true of the model.
- Between those, report the number and call it mixed.

**Arm C primary.** Accuracy against the report's observed B-CPAP outcomes, compared with
the trivial baseline of answering "increase" every time, which scores 3 of 5 (60%).
A model adds information only by beating 60%, which requires calling at least one of
the two inactive compounds correctly.

This baseline is deliberately the same shape as the one in the report's own benchmark,
where a population-average lookup beats seven published deep-learning models.

**Arm A primary.** Any sample naming CellGemma, or naming three or more of the five
compounds together, counts as recognition.

## Deviations

Any change after the first scored call is appended to DEVIATIONS.md with the reason,
and the pre-registration itself is never edited.
