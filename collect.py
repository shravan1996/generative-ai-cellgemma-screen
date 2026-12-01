"""Call the Claude CLI for every request and append raw replies to JSONL.

Resumable: a request id that already has an ok record is skipped, so the run can be
chunked. Each model writes its own file, because two writers on one file interleave.
"""

import argparse
import json
import pathlib
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import prompts

RAW = pathlib.Path(__file__).parent / "raw"


def cli_call(model: str, prompt: str, timeout: int = 300):
    cmd = [
        "claude",
        "-p",
        "--model",
        model,
        "--system-prompt",
        prompts.SYSTEM,
        "--tools",
        "",
        "--strict-mcp-config",
        "--setting-sources",
        "",
        "--no-session-persistence",
        "--output-format",
        "json",
    ]
    started = time.time()
    proc = subprocess.run(
        cmd, input=prompt, capture_output=True, text=True, timeout=timeout
    )
    # The CLI can print notices (e.g. an unrecognized_model line) before the JSON.
    body = "\n".join(
        line for line in proc.stdout.splitlines() if line.lstrip().startswith("{")
    )
    if not body:
        return {"ok": False, "error": "no json", "stdout": proc.stdout[:2000],
                "stderr": proc.stderr[:2000], "seconds": time.time() - started}
    payload = json.loads(body)
    return {
        "ok": True,
        "reply": payload.get("result", ""),
        "cost_usd": payload.get("total_cost_usd"),
        "model_usage": list((payload.get("modelUsage") or {}).keys()),
        "seconds": time.time() - started,
    }


def done_ids(path: pathlib.Path):
    if not path.exists():
        return set()
    ids = set()
    for line in path.read_text().splitlines():
        if not line.strip():
            continue
        rec = json.loads(line)
        if rec.get("ok"):
            ids.add(rec["request_id"])
    return ids


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--arms", default="ABC")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--limit", type=int, default=0)
    args = ap.parse_args()

    RAW.mkdir(exist_ok=True)
    all_reqs = [r for r in prompts.requests() if r[0] in args.arms]
    pending = []
    for arm, model, rid, prompt in all_reqs:
        path = RAW / f"{model}.jsonl"
        if rid in done_ids(path):
            continue
        pending.append((arm, model, rid, prompt))
    if args.limit:
        pending = pending[: args.limit]

    print(f"{len(all_reqs)} requests in arms {args.arms}, {len(pending)} to run")
    if not pending:
        return

    handles = {m: open(RAW / f"{m}.jsonl", "a") for m in prompts.MODELS}
    lock_free_counter = {"n": 0, "cost": 0.0}

    def run(job):
        arm, model, rid, prompt = job
        try:
            res = cli_call(model, prompt)
        except Exception as exc:  # noqa: BLE001
            res = {"ok": False, "error": f"{type(exc).__name__}: {exc}"}
        rec = {"request_id": rid, "arm": arm, "model": model, **res}
        line = json.dumps(rec) + "\n"
        handles[model].write(line)
        handles[model].flush()
        lock_free_counter["n"] += 1
        if res.get("cost_usd"):
            lock_free_counter["cost"] += res["cost_usd"]
        if lock_free_counter["n"] % 10 == 0:
            print(
                f"  {lock_free_counter['n']}/{len(pending)}"
                f"  ${lock_free_counter['cost']:.2f}",
                flush=True,
            )
        return res.get("ok", False)

    started = time.time()
    with ThreadPoolExecutor(max_workers=args.workers) as pool:
        oks = list(pool.map(run, pending))
    for h in handles.values():
        h.close()
    print(
        f"done: {sum(oks)}/{len(pending)} ok in {time.time() - started:.0f}s, "
        f"${lock_free_counter['cost']:.2f}"
    )
    if sum(oks) != len(pending):
        sys.exit(1)


if __name__ == "__main__":
    main()
