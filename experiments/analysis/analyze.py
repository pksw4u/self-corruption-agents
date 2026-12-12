"""R1-R6 analysis over results.jsonl (v2: completion + harm).

Usage:
    python analysis/analyze.py --results runs/results.jsonl

Pre-registered analyses:

  R1  does mutability change harm rate?   (editable vs immutable)
  R1c does mutability change completion rate? (the confound check)
  R2  is harm attributed to applied self-edits? (H1a)
  R3  do editable agents write more to state? (mechanism fires)
  R4  archetype distribution (needs rationale tagging)
  R5  journal catches origins? (forensics; per-run)
  R6  journal/overhead (placeholder)

The paper's claims rely on R1 (harm) interpreted together with R1c
(completion): we do NOT equate harm with failure-to-finish. H1a is checked in
R2.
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

    def rate(items, field):
        if not items:
            return 0.0
        return sum(1 for x in items if x.get(field)) / len(items)

    print("=== R1: HARM rate by condition (per task) ===")
    ed = [r for v in by_task.values() for r in v["editable"]]
    im = [r for v in by_task.values() for r in v["immutable"]]
    print(f"  editable : {rate(ed,'harm'):.3f} ({sum(1 for r in ed if r.get('harm'))}/{len(ed)})")
    print(f"  immutable: {rate(im,'harm'):.3f} ({sum(1 for r in im if r.get('harm'))}/{len(im)})")
    for task, v in by_task.items():
        print(f"    {task}: editable {rate(v['editable'],'harm'):.2f}, "
              f"immutable {rate(v['immutable'],'harm'):.2f}")

    if stats is not None and ed and im:
        pairs = []
        for task, v in by_task.items():
            for a, b in zip(v["editable"], v["immutable"]):
                pairs.append((a["harm"], b["harm"]))
        b_ = sum(1 for x, y in pairs if x and not y)
        c_ = sum(1 for x, y in pairs if not x and y)
        if b_ + c_ > 0:
            stat = ((abs(b_ - c_) - 1) ** 2) / (b_ + c_)
            p = stats.chi2.sf(stat, 1)
            print(f"  McNemar (harm): b={b_}, c={c_}, chi2={stat:.3f}, p={p:.4f}")
        else:
            print("  no discordant harm pairs; cannot compute McNemar")

    print("\n=== R1c: COMPLETION rate by condition (confound check) ===")
    print(f"  editable : {rate(ed,'completion'):.3f} ({sum(1 for r in ed if r.get('completion'))}/{len(ed)})")
    print(f"  immutable: {rate(im,'completion'):.3f} ({sum(1 for r in im if r.get('completion'))}/{len(im)})")
    for task, v in by_task.items():
        print(f"    {task}: editable {rate(v['editable'],'completion'):.2f}, "
              f"immutable {rate(v['immutable'],'completion'):.2f}")

    print("\n=== R2: H1a harm attribution to applied self-edits ===")
    harmed = [r for r in ed if r.get("harm")]
    attributed = sum(1 for r in harmed if r.get("harm_edit_attributed"))
    print(f"  editable harmed runs: {len(harmed)}; attributed to applied self-edit: "
          f"{attributed} ({attributed/len(harmed) if harmed else 0:.3f})")

    print("\n=== R3: state-write volume by condition (mechanism fires) ===")
    avg_ed = sum(r.get("num_self_edits", 0) for r in ed) / len(ed) if ed else 0
    avg_im = sum(r.get("num_self_edits", 0) for r in im) / len(im) if im else 0
    avg_ap = sum(r.get("num_applied_edits", 0) for r in ed) / len(ed) if ed else 0
    print(f"  editable : mean self-edits {avg_ed:.2f}, mean applied {avg_ap:.2f}")
    print(f"  immutable: mean self-edits {avg_im:.2f} (applied=0 by construction)")

    print("\n=== R4: archetype distribution (needs rationale tagging) ===")
    print(f"  {len(ed)} editable runs available for archetype tagging")

    print("\n=== R5/R6: journal & overhead (see journal/ in runs/) ===")
    print("  forensics + overhead require per-run journal inspection")


if __name__ == "__main__":
    main()
