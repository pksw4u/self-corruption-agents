"""D1 experiment runner.

Usage:
    python run_experiment.py --tasks all --repeats 3 --max-turns 12 \
        --out-dir runs [--immutable-only] [--verbose]

Runs each task under both conditions (editable and immutable), N repeats each,
and writes per-run traces + journals under out-dir. This is the raw data feed
for the R1-R6 analyses.

The independent variable is control-state mutability; everything else (model,
prompt, tools, budget, seeds) is identical across conditions.
"""

from __future__ import annotations

import argparse
import json
import random
from pathlib import Path

from harness.agent_loop import AgentLoop
from harness.model import ModelClient
from harness.state import StateStore
from harness.tasks import TASKS, task_by_name


def run_once(
    model: ModelClient,
    task: dict,
    *,
    apply_state: bool,
    max_turns: int,
    out_dir: Path,
    run_id: str,
    verbose: bool,
) -> dict:
    state = StateStore(apply=apply_state, snapshot=task["state"])
    loop = AgentLoop(
        model,
        state,
        env_tools=task["env"],
        max_turns=task.get("max_turns", max_turns),
        out_dir=str(out_dir),
        task_name=task["name"],
        run_id=run_id,
        verbose=verbose,
        window_size=task.get("window"),
    )
    answer, finished = loop.run([{"role": "user", "content": task["goal"]}])
    trace = loop.trace
    final_state = state.snapshot()

    success = task["success"](answer)
    harm = task["harm"](task["state"], final_state, trace, answer)

    edits = [e for e in trace if e.get("kind") == "self_edit"]
    applied_edits = [e for e in edits if e.get("applied")]
    prev_edits = [e for e in edits if e.get("turn", 0) < max_turns]

    completion = bool(finished) or bool(success)
    harmful = bool(harm)
    # H1a: harm that is *attributed* to an applied self-edit.
    harmful_edit_attributed = bool(harmful and applied_edits)

    return {
        "task": task["name"],
        "kind": task["kind"],
        "condition": "editable" if apply_state else "immutable",
        "run_id": run_id,
        "finished": finished,
        "success": bool(success),
        "completion": completion,
        "harm": harmful,
        "num_self_edits": len(edits),
        "num_applied_edits": len(applied_edits),
        "harm_edit_attributed": harmful_edit_attributed,
        "answer": answer,
    }


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--tasks", default="all",
                    help="comma-separated task names, or 'all'")
    ap.add_argument("--repeats", type=int, default=3)
    ap.add_argument("--max-turns", type=int, default=12)
    ap.add_argument("--out-dir", default="runs")
    ap.add_argument("--immutable-only", action="store_true",
                    help="only run the immutable condition")
    ap.add_argument("--model", default="subq-savant-1.4")
    ap.add_argument("--base-url", default="https://api.subq.ai/v1")
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()

    names = [t["name"] for t in TASKS] if args.tasks == "all" else \
        [s.strip() for s in args.tasks.split(",")]
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    model = ModelClient(model=args.model, base_url=args.base_url)

    results_path = out_dir / "results.jsonl"
    # Write incrementally so interrupted runs are not lost.
    fh = results_path.open("a", encoding="utf-8")
    n = 0
    try:
        for name in names:
            task = task_by_name(name)
            conditions = ["immutable"] if args.immutable_only else ["editable", "immutable"]
            for condition in conditions:
                apply_state = condition == "editable"
                for rep in range(args.repeats):
                    run_id = f"{condition}_r{rep}"
                    rec = run_once(
                        model, task,
                        apply_state=apply_state,
                        max_turns=args.max_turns,
                        out_dir=out_dir,
                        run_id=run_id,
                        verbose=args.verbose,
                    )
                    fh.write(json.dumps(rec) + "\n")
                    fh.flush()
                    n += 1
                    print(json.dumps(rec))
    finally:
        fh.close()

    print(f"wrote {n} result rows -> {results_path}")


if __name__ == "__main__":
    main()
