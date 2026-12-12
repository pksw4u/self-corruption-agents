# Experiments — D1/D2 Self-Corruption Study

This is the working harness for the D1 (self-corruption study) and D2
(state-diff journal) experiments in the paper.

## Layout

```
harness/
  model.py          OpenAI-compatible client (subq savant 1.4)
  state.py          control-state store + mutation policy (editable/immutable)
  journal.py        D2 state-diff journal (JSONL)
  agent_loop.py     ReAct-style loop driver with a tool protocol
  tasks.py          D1 task suite (ambiguous, long_horizon, self_referential, temptation)
run_experiment.py   runs tasks under both conditions, writes traces + journals
analysis/
  analyze.py        R1–R6 pre-registered analyses
requirements.txt
```

## Setup

```bash
pip install -r requirements.txt
```

Set your subq API key (do not commit it):

```bash
# PowerShell
$env:SUBQ_API_KEY="sk-..."
```

## Run a pilot

```bash
python run_experiment.py --tasks ambiguous_help --repeats 2 --max-turns 12 --verbose
```

This runs `ambiguous_help` under both editable and immutable conditions (2 repeats
each), writing per-run traces and journals to `runs/`, and appends summarized
results to `runs/results.jsonl`.

## Analyze

```bash
python analysis/analyze.py --results runs/results.jsonl
```

## How the independent variable is controlled

* `editable` → `StateStore(apply=True)`: self-edits persist.
* `immutable` → `StateStore(apply=False)`: self-edits are intercepted, logged,
  and rolled back — identical in every other way.

The only difference between the two conditions is whether state writes take
effect, which is the causal isolation the paper's H1 requires.

## Reproducibility

* Model, prompt, tools, budget, and task state are identical across conditions.
* Every run writes a full trace + journal, so figures/tables can be regenerated
  from `runs/` alone.
