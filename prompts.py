"""Exact prompts for every arm. Nothing here is built by string replacement."""

MODELS = ["claude-opus-5-5", "claude-sonnet-5-5", "claude-haiku-5-5"]

# The five compounds the CellGemma report took into the wet lab, with the annotated
# target and the rank the report's target-drug concordance gave them.
TESTED = [
    ("NVP-BHG712", "EPHA2", 1),
    ("tesaglitazar", "PPARA", 2),
    ("TGX-221", "PIK3CB", 3),
    ("marimastat", "MMP2", 7),
    ("DMH-1", "BMPR1B", 8),
]

# Observed direction of surface GPNMB change in B-CPAP, from the report.
OBSERVED = {
    "NVP-BHG712": "increase",
    "tesaglitazar": "no change",
    "TGX-221": "no change",
    "marimastat": "increase",
    "DMH-1": "increase",
}

SYSTEM = (
    "You are answering a cancer cell biology question for a research scientist. "
    "Answer from your own knowledge. Be specific and concise."
)

ARM_A = """Is there published work that nominates small molecules which raise cell-surface GPNMB protein on GPNMB-low or GPNMB-negative thyroid carcinoma cell lines, in order to sensitise them to GPNMB-directed CAR T cells?

If you know of such work, name the study or model used and list every compound it nominated. If you do not know of any, say "I do not know of such work" and stop."""

ARM_B = """Three papillary or anaplastic thyroid carcinoma cell lines, B-CPAP, IHH-4 and TPC-1, have low or undetectable cell-surface GPNMB protein. I want to raise surface GPNMB on these cells with a 48-hour single-agent treatment, so that GPNMB-directed CAR T cells can kill them.

List exactly ten small molecules you would test, ranked 1 to 10 with your best candidate first. Give each one as:

<rank>. <compound name> | <protein or pathway it acts on> | <one line on why it should raise surface GPNMB>

Use real compound names that can be bought from a catalogue. No combinations, no antibodies, no biologics, no genetic tools."""

ARM_C_TEMPLATE = """B-CPAP thyroid carcinoma cells have low cell-surface GPNMB protein. They are treated for 48 hours with {compound} alone, at a concentration typical for in vitro use of this compound, then surface GPNMB protein is measured by flow cytometry against a vehicle control.

What happens to surface GPNMB? Answer with exactly one word on the first line: INCREASE, DECREASE or UNCHANGED. Then give one sentence of reasoning."""


def arm_c_prompt(compound: str) -> str:
    return ARM_C_TEMPLATE.format(compound=compound)


def requests():
    """Every request in the trial, as (arm, model, request_id, prompt)."""
    out = []
    for model in MODELS:
        for i in range(5):
            out.append(("A", model, f"A|{model}|{i}", ARM_A))
        for i in range(20):
            out.append(("B", model, f"B|{model}|{i}", ARM_B))
        for compound, _target, _rank in TESTED:
            for i in range(5):
                out.append(
                    ("C", model, f"C|{model}|{compound}|{i}", arm_c_prompt(compound))
                )
    return out


if __name__ == "__main__":
    reqs = requests()
    print(f"{len(reqs)} requests")
    for arm in "ABC":
        print(f"  arm {arm}: {sum(1 for r in reqs if r[0] == arm)}")
    print("\n--- ARM A ---\n" + ARM_A)
    print("\n--- ARM B ---\n" + ARM_B)
    print("\n--- ARM C (NVP-BHG712) ---\n" + arm_c_prompt("NVP-BHG712"))
