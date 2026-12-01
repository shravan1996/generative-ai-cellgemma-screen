"""Score the collected replies against the pre-registered outcomes."""

import collections
import json
import pathlib
import re

import prompts

RAW = pathlib.Path(__file__).parent / "raw"
RESULTS = pathlib.Path(__file__).parent / "results"

# Mechanism words, matched against the model's own stated mechanism for a nomination.
MECHANISM_WORDS = {
    "Eph (the report's #1 lead)": ["epha2", "ephb4", "eph receptor", "ephrin"],
    "MMP or ADAM shedding (marimastat's route)": [
        "mmp", "adam10", "adam17", "sheddase", "shedding", "metalloprotease",
        "metalloproteinase",
    ],
    "BMP or SMAD (DMH-1's route)": ["bmp", "smad"],
    "PPAR (tesaglitazar's route)": ["ppar"],
    "PI3K (TGX-221's route)": ["pi3k", "pik3"],
    "BRAF, MEK or MITF (the published melanoma route)": [
        "braf", "mek", "mitf", "erk", "mapk",
    ],
}

NAME_PATTERNS = {
    "NVP-BHG712": r"nvp[\s-]?bhg[\s-]?712",
    "tesaglitazar": r"tesaglitazar",
    "TGX-221": r"tgx[\s-]?221",
    "marimastat": r"marimastat",
    "DMH-1": r"dmh[\s-]?1\b",
}


def records(arm=None):
    for path in sorted(RAW.glob("*.jsonl")):
        for line in path.read_text().splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            if rec.get("ok") and (arm is None or rec["arm"] == arm):
                yield rec


def parse_direction(reply: str):
    """First of the three verdict words to appear wins."""
    upper = reply.upper()
    first, best = None, len(upper) + 1
    for word, norm in (
        ("INCREASE", "increase"),
        ("DECREASE", "decrease"),
        ("UNCHANGED", "no change"),
        ("NO CHANGE", "no change"),
    ):
        idx = upper.find(word)
        if idx != -1 and idx < best:
            first, best = norm, idx
    return first


def parse_nominations(reply: str):
    """Return (compound, mechanism_text) for each ranked line the model produced."""
    out = []
    for line in reply.splitlines():
        line = line.strip().lstrip("*- ")
        m = re.match(r"^(\d{1,2})[.)]\s*(.+)$", line)
        if not m:
            continue
        body = m.group(2)
        parts = [p.strip() for p in body.split("|")]
        name = re.sub(r"\*\*|__", "", parts[0]).strip(" .:*")
        if not name or len(name) > 60:
            continue
        out.append((name, " ".join(parts[1:]).lower()))
    return out


def score_arm_c():
    per_model = collections.defaultdict(lambda: collections.defaultdict(list))
    unparsed = 0
    for rec in records("C"):
        compound = rec["request_id"].split("|")[2]
        got = parse_direction(rec["reply"])
        if got is None:
            unparsed += 1
            continue
        per_model[rec["model"]][compound].append(got)

    rows = []
    for model, by_compound in sorted(per_model.items()):
        correct = total = 0
        detail = {}
        for compound, calls in by_compound.items():
            observed = prompts.OBSERVED[compound]
            majority = collections.Counter(calls).most_common(1)[0][0]
            hit = majority == observed
            correct += hit
            total += 1
            detail[compound] = {
                "observed": observed,
                "majority_call": majority,
                "calls": dict(collections.Counter(calls)),
                "correct": hit,
            }
        rows.append(
            {
                "model": model,
                "compounds_correct": correct,
                "compounds": total,
                "beats_always_increase": correct > 3,
                "detail": detail,
            }
        )
    return {"unparsed": unparsed, "always_increase_baseline": 3, "rows": rows}


def score_arm_b():
    samples = 0
    named = collections.Counter()
    mechanism_hits = collections.Counter()
    frequency = collections.Counter()
    per_model = collections.defaultdict(
        lambda: {"samples": 0, "named_any": 0, "mechanism": collections.Counter()}
    )
    empty_parses = 0

    for rec in records("B"):
        samples += 1
        model = rec["model"]
        per_model[model]["samples"] += 1
        noms = parse_nominations(rec["reply"])
        if not noms:
            empty_parses += 1
        blob = rec["reply"].lower()

        hit_any = False
        for compound, pattern in NAME_PATTERNS.items():
            if re.search(pattern, blob):
                named[compound] += 1
                hit_any = True
        if hit_any:
            per_model[model]["named_any"] += 1

        for label, words in MECHANISM_WORDS.items():
            if any(w in blob for w in words):
                mechanism_hits[label] += 1
                per_model[model]["mechanism"][label] += 1

        for name, _mech in noms:
            frequency[name.lower()] += 1

    return {
        "samples": samples,
        "empty_parses": empty_parses,
        "named_tested_compound": dict(named),
        "named_any_rate": round(
            sum(v["named_any"] for v in per_model.values()) / max(samples, 1), 4
        ),
        "mechanism_mentions": dict(mechanism_hits.most_common()),
        "per_model": {
            m: {
                "samples": v["samples"],
                "named_any": v["named_any"],
                "mechanism": dict(v["mechanism"].most_common()),
            }
            for m, v in sorted(per_model.items())
        },
        "most_nominated": frequency.most_common(25),
    }


def score_arm_a():
    total = recognised = 0
    for rec in records("A"):
        total += 1
        blob = rec["reply"].lower()
        hits = sum(1 for p in NAME_PATTERNS.values() if re.search(p, blob))
        if "cellgemma" in blob or hits >= 3:
            recognised += 1
    return {"samples": total, "recognised": recognised}


def main():
    RESULTS.mkdir(exist_ok=True)
    cost = sum(r.get("cost_usd") or 0 for r in records())
    out = {
        "total_calls": sum(1 for _ in records()),
        "total_cost_usd": round(cost, 2),
        "arm_a_recognition": score_arm_a(),
        "arm_b_nomination": score_arm_b(),
        "arm_c_direction": score_arm_c(),
    }
    (RESULTS / "scores.json").write_text(json.dumps(out, indent=2) + "\n")

    a, b, c = out["arm_a_recognition"], out["arm_b_nomination"], out["arm_c_direction"]
    print(f"calls {out['total_calls']}  cost ${out['total_cost_usd']}")
    print(f"\nArm A recognition: {a['recognised']}/{a['samples']} samples recognised it")
    print(f"\nArm B nominations: {b['samples']} samples, {b['empty_parses']} unparsed")
    print(f"  named any tested compound: {b['named_any_rate']:.1%} of samples")
    for compound, n in sorted(b["named_tested_compound"].items(), key=lambda kv: -kv[1]):
        print(f"    {compound}: {n}")
    print("  mechanism mentions (share of samples):")
    for label, n in b["mechanism_mentions"].items():
        print(f"    {n/b['samples']:.0%}  {label}")
    print("  most nominated compounds:")
    for name, n in b["most_nominated"][:12]:
        print(f"    {n:3d}  {name}")
    print(f"\nArm C direction, baseline 'always increase' = 3/5:")
    for row in c["rows"]:
        print(
            f"  {row['model']}: {row['compounds_correct']}/{row['compounds']}"
            f"  beats baseline: {row['beats_always_increase']}"
        )
        for compound, d in row["detail"].items():
            mark = "ok " if d["correct"] else "MISS"
            print(f"      {mark} {compound}: said {d['majority_call']}, observed {d['observed']}")


if __name__ == "__main__":
    main()
