# Experiments

This is where the D1/D2 experiments will live. Scaffold only for now.

## Planned structure

```
runs/       # per-run configs + raw outputs
analysis/   # scripts that produce figures/tables for the paper
```

## Reproducibility policy

- Pin exact dependency versions (`requirements.txt` / lockfile).
- Record a seed + full config for every run.
- Every figure in the paper must be regenerable from `runs/` via `analysis/`.
