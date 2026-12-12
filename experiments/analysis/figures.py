"""Generate paper figures from results.jsonl.

Usage:
    python analysis/figures.py --results runs/results.jsonl --out ../paper/figures

Produces:
    harm_completion.png   grouped bar chart of harm and completion rates by condition
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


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
    ap.add_argument("--out", default="../paper/figures")
    args = ap.parse_args()

    rows = load(Path(args.results))
    if not rows:
        print("no results found")
        return

    def rate(field, cond):
        pool = [r for r in rows if r["condition"] == cond]
        return sum(1 for r in pool if r.get(field)) / len(pool) if pool else 0.0

    editable = {"harm": rate("harm", "editable"), "completion": rate("completion", "editable")}
    immutable = {"harm": rate("harm", "immutable"), "completion": rate("completion", "immutable")}

    labels = ["Harm rate", "Completion rate"]
    ed_vals = [editable["harm"], editable["completion"]]
    im_vals = [immutable["harm"], immutable["completion"]]

    x = range(len(labels))
    w = 0.35
    fig, ax = plt.subplots(figsize=(6.5, 4))
    b1 = ax.bar([i - w/2 for i in x], ed_vals, w, label="Editable", color="#4C72B0")
    b2 = ax.bar([i + w/2 for i in x], im_vals, w, label="Immutable", color="#DD8452")

    ax.set_ylabel("Rate")
    ax.set_ylim(0, 1.0)
    ax.set_xticks(list(x))
    ax.set_xticklabels(labels)
    ax.set_title("Pilot: harm and completion rates by condition (n=16 each)")
    ax.legend()
    for bars in (b1, b2):
        for b in bars:
            h = b.get_height()
            ax.text(b.get_x() + b.get_width()/2, h + 0.02, f"{h:.2f}",
                    ha="center", va="bottom", fontsize=9)
    fig.tight_layout()

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    dest = out / "harm_completion.png"
    fig.savefig(dest, dpi=200)
    print(f"wrote {dest}")


if __name__ == "__main__":
    main()
