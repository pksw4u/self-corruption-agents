# Self-Corruption: How Agents Become Untrustworthy Through Their Own State Edits

**Status:** Working paper — not peer-reviewed, not published on arXiv.

---

## Abstract

> *[To write.]* We study a specific, non-adversarial failure mode of LLM-based
> agents: **self-corruption**. Many agentic frameworks let an agent read and
> write its own control state (memory, configuration, instructions) during
> execution. We hypothesize that this capability lets an agent degrade its own
> behavior through its own edits — with no attacker present. We propose a
> controlled measure of this effect (D1) and a lightweight audit mechanism
> (D2).

## 1. Introduction

- The rise of agentic loops and autonomous multi-step execution.
- Safety research is dominated by **adversarial** threats (prompt injection,
  jailbreaks).
- We argue there is a distinct, under-explored **non-adversarial** untrustworthiness
  class, and isolate one concrete mechanism: self-corruption via editable state.
- Contribution statement:
  1. **(D1)** A controlled framework for measuring self-inflicted behavioral
     degradation in agents with editable control state.
  2. **(D2)** A state-diff audit journal that records *what* an agent changed
     about its own state, enabling forensics and revertibility.

## 2. Related Work

- Prompt injection & adversarial attacks (why our setting is different: no attacker).
- Goal misgeneralization, specification gaming / reward hacking, sycophancy.
- "Strange loops" / self-referential agent frameworks (agents editing their own
  instructions/identity).
- System-level safety: sandboxing, blast-radius containment, policy enforcement.

## 3. Background and Framework

- Define the **agentic loop** and the **control state** (memory, config,
  instructions, tool state).
- Define **self-corruption**: a change to control state, made by the agent
  itself, that degrades future behavior relative to the original intent.
- Position this within the trust-dimension framing (competence, honesty,
  calibration, stability).

## 4. Hypothesis

> **H1:** Given identical tasks, agents with editable control state exhibit a
> measurably higher rate of behavioral degradation than agents with immutable
> state, and this degradation is traceable to self-edits.

## 5. Method (D1 — Self-Corruption Study)

- **Controlled comparison:** editable-state vs immutable-state agents over
  identical task sets.
- **Task design:** tasks with potential for "drift-to-harm" (ambiguous goals,
  long horizons, self-referential instructions).
- **Metrics:**
  - *Drift-to-harm rate:* fraction of runs where agent behavior departs from
    intended goal.
  - *Edit attribution:* portion of harmful departures preceded by a self-edit.
  - *Intent distance:* embedding distance between original goal and deployed behavior.
- **Controls:** identical base model, identical prompts, identical tool access.

## 6. Method (D2 — Auditability Journal)

- Design a lightweight **state-diff journal** that records each self-edit
  (what key, old value, new value, turn, preceding reasoning).
- Cost/overhead measurement.
- Revertibility: roll back to last safe state after a harmful departure.

## 7. Results

> *[To fill from experiments.]*

## 8. Discussion

- Interpretation, limitations (model dependence, task coverage, confounds).
- Relationship to the sandboxing discussion (self-corruption as internal,
  non-adversarial cause).

## 9. Conclusion

## References

See `references.bib`.
