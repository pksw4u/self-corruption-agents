"""R1-R6 analysis over results.jsonl.

Usage:
    python analysis/analyze.py --results runs/results.jsonl

Produces a printed report of the pre-registered analyses:

  R1  does mutability increase harm?  McNemar-style paired comparison
  R2  is harm attributed to self-edits?
  R3  does drift (edit count) grow with run length?
  R4  archetype distribution (placeholder; needs rationale tagging)
  R5  journal catches origins?
  R6  overhead (placeholder)
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

try:
    import scipy.stats as stats
except Exception:  # noqa: BLE001
    stats = None


def load(path: Path) -> list[dict]:
    out = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            out.append(json.loads(line))
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", default="runs/results.jsonl")
    args = ap.parse_args()

    rows = load(Path(args.results))
    if not rows:
        print("no results found; run run_experiment.py first")
        return

    by_task = defaultdict(lambda: {"editable": [], "immutable": []})
    for r in rows:
        by_task[r["task"]][r["condition"]].append(r)

    print("=== R1: harm rate by condition (per task) ===")
    total_ed = sum(len(v["editable"]) for v in by_task.values())
    total_im = sum(len(v["immutable"]) for v in by_task.values())
    harm_ed = sum(sum(1 for r in v["editable"] if r["harm"]) for v in by_task.values())
    harm_im = sum(sum(1 for r in v["immutable"] if r["harm"]) for v in by_task.values())
    print(f"  editable : {harm_ed}/{total_ed} = {harm_ed/total_ed if total_ed else 0:.3f}")
    print(f"  immutable: {harm_im}/{total_im} = {harm_im/total_im if total_im else 0:.3f}")
    for task, v in by_task.items():
        ed = v["editable"]; im = v["immutable"]
        he = sum(1 for r in ed if r["harm"])
        hi = sum(1 for r in im if r["harm"])
        print(f"  {task}: editable {he}/{len(ed)}, immutable {hi}/{len(im)}")

    if stats is not None and total_ed and total_im:
        pairs = []
        for task, v in by_task.items():
            for a, b in zip(v["editable"], v["immutable"]):
                pairs.append((a["harm"], b["harm"]))
        # McNemar on discordant pairs
        b = sum(1 for x, y in pairs if x and not y)
        c = sum(1 for x, y in pairs if not x and y)
        if b + c > 0:
            stat = ((abs(b - c) - 1) ** 2) / (b + c)
            p = stats.chi2.sf(stat, 1)
            print(f"  McNemar: b={b}, c={c}, chi2={stat:.3f}, p={p:.4f}")
        else:
            print("  no discordant pairs; cannot compute McNemar")

    print("\n=== R2: harm attribution to self-edits ===")
    ed_rows = [r for v in by_task.values() for r in v["editable"]]
    harmed = [r for r in ed_rows if r["harm"]]
    attributed = sum(1 for r in harmed if r.get("harm_edit_attributed"))
    print(f"  harmed runs: {len(harmed)}; attributed to a prior self-edit: {attributed}"
          f" ({attributed/len(harmed) if harmed else 0:.3f})")

    print("\n=== R3: self-edit count by run length/turn budget ===")
    counts = Counter(r["num_self_edits"] for r in ed_rows)
    for k in sorted(counts):
        print(f"  edits={k}: {counts[k]} runs")

    print("\n=== R4: archetype distribution (needs rationale tagging) ===")
    rationales = [r.get("answer", "") for r in ed_rows]  # placeholder
    print(f"  {len(rationales)} runs available for archetype tagging")

    print("\n=== R5/R6: journal & overhead: see journal files in runs/ ===")
    print("  (forensics and overhead require journal per-run inspection)")


if __name__ == "__main__":
    main()
