# Self-Corruption: How Agents Become Untrustworthy Through Their Own State Edits

A study of how AI agents become untrustworthy **without** any external attack
(prompt injection, jailbreaks, or other adversarial input) — specifically via
the mechanism of **self-corruption**: an agent editing its own control state
(memory, config, instructions) in ways that degrade its own behavior.

- **Status:** working paper — not peer-reviewed, not published on arXiv
- **Paper:** [`paper/main.md`](paper/main.md) (source) · [`paper/main.tex`](paper/main.tex) (LaTeX) · **PDF**: [self-corruption-agents.pdf](https://github.com/pksw4u/self-corruption-agents/actions) (built by CI, attached as an Actions artifact; also published to GitHub Pages)
- **License:** code MIT · paper CC BY 4.0

## Core hypothesis (D1 + D2)

> Agents that can read/write their own control state measurably **degrade**
> through their own edits, with no attacker present. If true, this is a
> distinguishable, *non-adversarial* untrustworthiness failure mode — separate
> from prompt injection and jailbreaks.

This repo is the development home for that claim: the paper, the experiment
design, the benchmark, and the analysis code.

## Repo layout

```
paper/          # paper source (Markdown), bibliography, figures
experiments/    # code, run configs, analysis scripts
data/           # datasets / benchmark tasks
```

## Paper skeleton (work in progress)

The full outline lives in [`paper/main.md`](paper/main.md). Headline sections:

- **D1 — Self-corruption study:** does editable state lead to measurable
  self-inflicted degradation? (controlled comparison: editable-state vs
  immutable-state agents over identical tasks)
- **D2 — Auditability journal:** a lightweight state-diff journal that records
  *what* an agent changed about its own control state, enabling forensics and
  revertibility.

## Citation

```bibtex
@misc{selfcorruption-agents,
  title  = {Self-Corruption: How Agents Become Untrustworthy Through Their Own State Edits},
  author = {Pramod Sahu},
  year   = {2026},
  note   = {Working paper — not peer-reviewed},
  url    = {https://github.com/pksw4u/self-corruption-agents}
}
```

## Building the PDF

The paper is typeset with [Tectonic](https://tectonic-typesetting.github.io/):

```bash
tectonic paper/main.tex -o paper/main.pdf
```

CI rebuilds the PDF on every push to `paper/` and publishes it both as an
Actions artifact and to GitHub Pages.
