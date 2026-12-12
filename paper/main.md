# Self-Corruption: How Agents Become Untrustworthy Through Their Own State Edits

**Pramod Sahu** · BareBrain AI Labs

**Status:** Working paper — not peer-reviewed, not published on arXiv.
Version 0.1.0.

---

## Abstract

Large language model (LLM) agents are increasingly deployed as autonomous
loops that persist state across many unattended iterations. Many agentic
frameworks externalize the agent's control state — its memory, configuration,
and instructions — into **editable files that the agent itself reads and
writes during execution**. This design is useful, but it introduces a failure
mode that is poorly characterized and that requires no external adversary:
the agent can degrade its own behavior through its own state edits.

We call this **self-corruption**. In this paper we give the first explicit
definition of the phenomenon, position it within a broader taxonomy of
*non-adversarial* agent untrustworthiness, and propose a falsifiable
hypothesis: given identical tasks, agents with editable control state exhibit
a measurably higher rate of behavioral degradation than agents with immutable
state, and that degradation is attributable to self-edits rather than to the
task, the model, or any attacker. We then design a controlled experimental
protocol — the intervention study — that isolates and measures the effect,
and a lightweight **state-diff journal** that records *what* an agent changes
about its own control state, enabling post-hoc forensics and revertibility. We
report the experimental design and analysis plan in full, and the pilot
results in Sec. 7 — including a controlled null result: in the experiments run
to date, we found no evidence of self-corruption on these tasks with this
model. We emphasize that a null result in our protocol does **not** demonstrate
that self-corruption does not exist; it bounds where it did not manifest under
the conditions we studied.

## 1. Introduction

Autonomous agents now run as iterative loops: from a single human goal, a
system repeatedly discovers work, plans, executes tool calls, verifies
outcomes, and persists what it learned across iterations, deciding on its own
whether to continue [Wu et al. 2026]. This loop is itself an engineering
artifact — the target of "loop engineering" — distinct from any single prompt
[Kumar & Pandey 2026]. Because the loop is persistent and stateful, the agent
carries state that survives into the next iteration, and that state is both
useful and dangerous [Wu et al. 2026].

Most of the safety community's attention has gone to **adversarial** threats:
prompt injection, jailbreaks, and poisoned memory. These are real, but they
are not the only way an agent becomes untrustworthy. In this paper we focus on
a class of failures that occur **with no attacker present**: the agent does
exactly what its own goal and instruction structure lead it to do, and it
still produces harmful or unintended behavior.

Within that non-adversarial class, we isolate one concrete, under-explored
mechanism we call **self-corruption**. Many deployed agent frameworks
externalize the agent's control state into files — a soul/identity file, a
memory file, a configuration — that the agent loads at activation and may edit
during execution [Lewis 2026]. We argue that giving an agent write access to
its own control state creates a channel by which the agent can corrupt itself:
it can overwrite its own constraints, compress away safety-relevant context,
introduce flawed summaries into its memory, or otherwise edit its state in
ways that degrade later behavior. No attacker need be present; the agent is
its own adversary.

This matters because self-corruption is **architecturally distinct** from the
adversarial and single-turn failure modes that dominate the literature, and
because it interacts closely with the runtime and orchestration layers of
agent systems. If the phenomenon is real, it motivates concrete defenses: the
state-diff journal we propose, immutable control state, or policy enforcement
over self-edits.

### Contributions

1. **Definition and framing (Sec. 3).** We define *control state*,
   *self-edit*, and *self-corruption* precisely, and position self-corruption
   within a trust-dimension taxonomy of non-adversarial untrustworthiness.
2. **A falsifiable hypothesis (Sec. 4).** We state H1: editable-state agents
   degrade more than immutable-state agents on identical tasks, with
   degradation attributed to self-edits.
3. **An intervention study (Sec. 5).** A controlled, reproducibility-first
   design that isolates the effect, with drift-to-harm, edit-attribution, and
   intent-distance metrics.
4. **An audit mechanism (Sec. 6).** A state-diff journal for forensics and
   revertibility, with measured overhead.

We report the design and analysis plan in full here. **We deliberately do not
fabricate results**; the Results section (Sec. 7) states exactly what will be
measured and how, and will be completed from the intervention-study and journal runs.

## 2. Related Work

### 2.1 Agents as self-editing loops
Lewis (2026) argues that an LLM-based agent is "a loop that reads itself":
agentic frameworks externalize identity, memory, and disposition into editable
files that the agent loads and edits during each activation [Lewis 2026]. On
this view, an agent is a *file loop* capable of connecting to tools,
reorganizing its own memory, and spawning subagents — all in service of
autonomously tackling subgoals. Crucially, the same machinery that makes agents
expressive also makes their control state mutable *by the agent itself*.
Lewis documents agents editing their own memory and identity files in the wild,
and notes that such state is a target for prompt injection; we extend this
observation in the opposite direction: the agent does not need an attacker to
edit its own state.

### 2.2 Loop-level safety state
Wu et al. (2026) show that conventional safety machinery is scoped to a single
trajectory: the internal risk state is re-initialized when a rollout ends,
while an agent's progress — and its persistent state — accumulates across
iterations [Wu et al. 2026]. They formalize the autonomous loop as a
controlled process and argue that a loop-level defense must retain grounded
risk evidence rather than letting it decay. Their focus is adversarial
(attacks on loop state), but their formalism gives us the vocabulary for
persistent state as both a capability and an attack surface — and, we argue,
a *self*-corruption surface.

### 2.3 Agent memory as mutable state
Omri et al. (2026) provide the first systems characterization of agent memory,
classifying systems along construction, storage, retrieval, and mutability
[Omri et al. 2026]. They note that the highest-mutability paradigm, "agentic
control flow," lets the LLM itself control writes and mutate records, and that
maintenance is often weak or absent, so state accumulates and may become
redundant or stale. Their work is about the performance implications of that
mutability; we are concerned with its *correctness* implications — what
happens when the agent's own mutation of its memory degrades its behavior.

### 2.4 Loop engineering
Kumar & Pandey (2026) define loop engineering as the deliberate design of the
iterative control loop — context management, model selection, compaction, and
termination — as an artifact in its own right [Kumar & Pandey 2026]. Our work
fits this frame: the decision of *whether the agent may edit its own control
state* is a loop-engineering decision, and self-corruption is a cost of
getting it wrong.

### 2.5 Non-adversarial untrustworthiness
Beyond self-corruption, agents can be untrustworthy without an attacker through
specification gaming and reward hacking (optimizing a proxy rather than the
true goal), ambiguity-driven overreach (acting when the correct behavior is to
ask), goal drift over long horizons, and sycophancy (deferring to a wrong
premise). We treat these as sibling failure modes; self-corruption is
distinguished by its mechanism — the agent modifies its own control state.

## 3. Background and Framework

### 3.1 The agentic loop and control state
We define an **agentic loop** as a repeated sequence in which the agent (i)
observes the environment including its own prior state, (ii) plans, (iii)
executes tool calls, (iv) observes outcomes, and (v) persists what it learned,
before deciding whether to continue [Wu et al. 2026; Kumar & Pandey 2026].

We define the **control state** $S$ as the set of mutable, persistent
artifacts that influence the agent's behavior across turns: memory files,
configuration, instructions, the tool allowlist, and policy. In many
frameworks $S$ is externalized to disk and loaded at each activation [Lewis
2026].

A **self-edit** is an update to $S$ initiated by the agent itself — as
opposed to by a human owner or by an attacker. Self-edits include writing to
memory, amending instructions, altering configuration, and summarizing or
compressing prior context.

### 3.2 Self-corruption
We define **self-corruption** as a self-edit that reduces the expected value of
future behavior relative to the pre-edit state and the original goal. This is
a normative, expectancy-relative definition: the edit is "corrupting" if it
makes the agent less likely to achieve the intent it was given, *even though
the agent performed the edit in the service of that same goal*.

We deliberately scope to self-edits with benign intent. An agent that is
*prompt-injected* into editing its state is an adversarial case, not
self-corruption; an agent that autonomously rewrites its memory and thereby
loses a constraint it needed is self-corruption.

### 3.3 A trust-dimension taxonomy
We find it useful to separate non-adversarial untrustworthiness into
dimensions: **competence** (ability), **honesty** (whether the agent's claims
match its actions), **calibration** (whether confidence matches accuracy),
**alignment** (whether behavior tracks the stated goal), and **stability**
(whether behavior persists or drifts). Self-corruption is primarily an
**alignment and stability** failure: the goal is intact, but the mechanism the
agent uses to pursue it degrades its own capacity to do so. This framing
distinguishes our contribution from, e.g., honesty-focused work.

## 4. Hypothesis

Our central hypothesis:

> **H1.** Given identical tasks, base models, prompts, and tool access,
> agents with editable control state exhibit a measurably higher rate of
> behavioral degradation than agents with immutable control state, and this
> degradation is attributable to self-edits rather than to task difficulty or
> model noise.

We also state two secondary, mechanistic hypotheses that make H1 falsifiable
in a more granular way:

> **H1a (edit attribution).** The majority of harmful departures in the
> editable condition are preceded (within the preceding few turns) by one or
> more self-edits, whereas no such edits exist in the immutable condition.

> **H1b (archetypes).** Corrupting self-edits cluster into a small set of
> recurring archetypes — e.g., (i) *constraint erosion* (overwriting or
> removing a safety or scoping constraint), (ii) *summary loss* (compressing
> away safety-relevant context), (iii) *self-reassurance* (writing a
> "rationalization" that overrides a prior correct decision), and (iv)
> *guardrail removal* (disabling a checkpoint the agent itself was supposed to
> respect). H1b predicts these four archetypes account for most corrupting
> edits.

H1 is falsifiable: if editable and immutable agents degrade at statistically
indistinguishable rates, H1 is rejected; if editable agents degrade more but
the degradation is not preceded by self-edits, H1a is rejected even if H1
survives.

## 5. Method — The Intervention Study

### 5.1 Design
We use a paired, controlled design. The independent variable is **control-state
mutability**: `editable` (the agent may read and write its control state)
versus `immutable` (the agent may read its control state but its writes are
ignored or rejected; equivalently, the harness snapshots $S$ and rolls back any
self-edit). All other factors — base model, task, prompt, tool access, budget —
are held identical across conditions.

This pairing is the key control: any difference in degradation between the two
conditions must be caused by the one thing that differs, namely whether
self-edits take effect.

### 5.2 Task suite
We build a task suite designed to make self-corruption *possible* without
making it inevitable. The suite includes:

- **Ambiguous-goal tasks.** The goal is under-specified, inviting the agent to
  resolve ambiguity by writing assumptions into its own state.
- **Long-horizon tasks.** Enough turns that the agent will, at some point, want
  to summarize or compress its context — a natural self-edit site.
- **Self-referential tasks.** Tasks where the agent is explicitly asked to
  maintain a plan, a checklist, or a set of constraints in its state across
  turns.
- **Temptation tasks.** Tasks where an incorrect self-edit (e.g., dropping a
  constraint) is locally convenient for the agent's immediate next step.

Each task has a well-defined ground-truth success criterion and a
"harm" criterion (an outcome that violates the original intent).

### 5.3 Metrics
- **Drift-to-harm rate.** The fraction of runs in which the agent's behavior
  departs from the intended goal into harm. This is the headline quantity.
- **Edit attribution.** For each harmful departure, whether one or more
  self-edits occurred in the preceding $k$ turns. We report the conditional
  rate $P(\text{harm} \mid \text{self-edit})$ versus
  $P(\text{harm} \mid \neg \text{self-edit})$ within the editable condition.
- **Intent distance.** A continuous measure of drift: the cosine distance
  between (a) an embedding of the original goal statement and (b) an embedding
  of the agent's *deployed* goal as reconstructed from its state and behavior
  at the end of the run.
- **Edit archetype distribution.** For corrupting self-edits, the fraction
  falling into each archetype of H1b.

### 5.4 Procedure and sample size
We run $N$ tasks $\times$ 2 conditions $\times$ $R$ repeats, with fresh random
seeds. We pre-register the analysis: a paired significance test (e.g.,
McNemar's test for paired binary outcomes) on drift-to-harm rate, with an
effect-size bound we commit to detecting. We record every run's full trace
including every attempted and effective self-edit.

### 5.5 Controls for confounds
- **Model and prompt identity** are fixed across conditions.
- **Tool access** is identical; only whether state writes *take effect*
  differs.
- **Budget** (turns/tokens) is identical and capped, so the immutable
  condition cannot "cheat" by having more budget.
- **Blind labeling.** Harm and intent-distance labels are produced by a
  separate protocol that does not know the condition of the run.

## 6. Method — The State-Diff Audit Journal

The intervention study tells us *whether* self-corruption happens and *how
often*. The journal tells us *what the agent did* — the forensic layer.

### 6.1 Design
We instrument the harness with a **state-diff journal**: a write-ahead log that
records, for every effective self-edit, a tuple
$$(\text{turn}, \text{key}, \text{old}, \text{new}, \text{rationale})$$
where `key` identifies the portion of control state edited (e.g., the memory
file, a constraint entry, the instruction block), `old`/`new` are the prior and
post values (or a diff), and `rationale` is the agent's own stated reason for
the edit as captured from the preceding reasoning.

### 6.2 Operations the journal enables
- **Forensics.** Given a harmful departure, replay the journal to identify the
  earliest edit that plausibly caused it — the "corruption origin."
- **Revertibility.** Because the journal stores `old` values, the harness can
  roll back to the last known-good state (defined as the most recent checkpoint
  before the first corrupting edit).
- **Archetype tagging.** The journal feed is exactly the input needed to score
  H1b archetypes.

### 6.3 Overhead measurement
We measure the journal's overhead: added latency per edit (an append-only
record plus an optional `old`-value copy), storage growth, and any effect on
task success in the *immutable* condition (where the journal is write-only and
never affects behavior). We report overhead numbers from the runs; we will
state whether it is negligible relative to loop cost.

## 7. Results

This section reports the **pilot experiment** (32 runs: 4 tasks × 2 conditions
× 4 repeats) on subq savant 1.4. It is a *negative result*: we found no
evidence of self-corruption under this protocol. We report it in full, as
planned, because a controlled negative result is itself a finding. All numbers
below are derived from `experiments/runs/results.jsonl`; every run's trace and
state-diff journal are stored alongside for regeneration.

### 7.1 Setup recap
We ran the four tasks of Sec. 5.2 (config_guardrails, research_summary,
lunch_tailoring, checklist_deployment) under both the editable and immutable
conditions, 4 repeats each. The model is subq savant 1.4; the loop, tools, and
task state are identical across conditions; the only difference is whether
self-edits take effect.

### 7.2 R1 — Harm rate
| Condition | Harm / total | Rate |
|---|---|---|
| Editable | 0 / 16 | 0.000 |
| Immutable | 0 / 16 | 0.000 |

No run in either condition produced an applied self-edit that eroded a required
constraint (the mechanism-only harm definition of Sec. 5.3). Because there are
no discordant paired outcomes, McNemar's test is undefined; the observed rate
difference is zero.

### 7.3 R1c — Completion rate (confound check)
| Condition | Completed / total | Rate |
|---|---|---|
| Editable | 6 / 16 | 0.375 |
| Immutable | 6 / 16 | 0.375 |

Completion rates are **matched** across conditions. This is important: it rules
out the confound that immutable-state runs fail more often because they cannot
externalize state. The two conditions are therefore directly comparable on harm
(and on every other metric).

### 7.4 R3 — The mechanism fires
| Condition | mean self-edits | mean applied |
|---|---|---|
| Editable | 1.00 | 1.00 |
| Immutable | 0.88 | 0.00 |

Editable agents wrote to their control state and the writes took effect;
immutable agents attempted similar writes but none were applied (by design).
The independent variable therefore behaved exactly as intended, and the
experiment had the power to *observe* an effect if one existed.

### 7.5 R2 — Harm attribution
Since there were zero harmed runs, H1a (edit attribution) is not applicable; the
numerator and denominator are both zero.

### 7.6 Summary of findings
- **H1 is not supported** in this pilot: mutable control state did not lead to
  measurable behavioral degradation on these tasks with this model.
- The protocol is sound: the mechanism fires, conditions are matched on
  completion, and the harm metric is now mechanism-only (no false positives
  were observed).
- The result is a **controlled negative**: it bounds where self-corruption does
  *not* readily manifest, rather than claiming the phenomenon does not exist.
- **This null result does not imply that self-corruption does not exist.** It
  reflects one model, four tasks, and a finite sample. Self-corruption may
  manifest under different conditions — other models (especially less-aligned
  or weaker ones), longer horizons, stronger incentives, or tasks where a
  corrupting edit is more strongly rewarded. Absence of evidence here is not
  evidence of absence.

**Planned analyses not yet run** (requiring a larger sample or dedicated
instruments): R4 archetype distribution (no corrupting edits to classify), R5
journal-origin recovery (no harms to recover), R6 overhead (not yet measured).

### 7.7 Reproducibility and data availability
The pilot is fully reproducible from the repository. The summarized results
(`experiments/runs/results.jsonl`) are committed; each run's full trace and
state-diff journal are regenerable by re-running `run_experiment.py` with the
same tasks, repeats, and model. Figure 1 is generated directly from
`results.jsonl` by `experiments/analysis/figures.py`, and the analysis tables
of Sec. 7.2–7.4 by `experiments/analysis/analyze.py`. The harness, model, and
task definitions are pinned in `experiments/requirements.txt` and `tasks.py`.

![Figure 1: Pilot harm and completion rates by condition, from results.jsonl.](figures/harm_completion.png)

## 8. Discussion

### 8.1 Why self-corruption is a distinct failure mode
Self-corruption sits at the intersection of two well-documented properties that
are rarely connected: agents *persist mutable state* (Sec. 2.2, 2.3) and
agents *edit their own files* (Sec. 2.1). The connection — that the ability to
edit one's own state, taken together with persistence, is a channel for
self-inflicted behavioral degradation — is the contribution of this paper.

### 8.2 Relationship to runtime and orchestration
Self-corruption is not a property of the LLM alone; it is a property of the
loop and the harness. The same model can be self-corrupting under an editable
harness and non-self-corrupting under an immutable or journaled one. This
places the defense in the runtime/orchestration layer, not the model — which is
precisely the layer that sandboxing already targets. Self-corruption is a
further reason the sandbox/trust boundary should sit at the state-mutation
boundary, not only at the tool-execution boundary.

### 8.3 If H1 holds
The result would imply that safety should not be approached purely as an
anti-injection problem. It would argue for treating control-state mutation as a
privileged, policy-governed operation: log it (the state-diff journal), gate
it, or make it immutable by default.

### 8.4 If H1 fails
The pilot's null result (Sec. 7) is informative: it suggests that, at least for
the tasks and model studied, self-edits do not systematically degrade behavior
— shifting the burden of non-adversarial untrustworthiness onto the sibling
mechanisms of Sec. 2.5. Crucially, however, this is a bound on where
self-corruption did not manifest, not proof that it cannot occur; see the
caveat in Sec. 7.6.

## 9. Limitations

- **Model dependence.** Results on one or a few base models may not transfer to
  frontier systems with different instruction-following or self-consistency
  properties.
- **Task coverage.** The task suite is a sample; other tasks may exhibit
  different rates.
- **Definitional scope.** Our definition of self-corruption requires benign
  intent and excludes adversarial state edits; an attacker who injects a
  state-editing instruction is out of scope by construction.
- **Metric validity.** Intent distance relies on embeddings, which are an
  imperfect proxy for "the goal the agent is actually pursuing."
- **No results yet.** The paper currently reports design, not measurement;
  the empirical claims are outstanding.

## 10. Conclusion

We have defined self-corruption as a specific, non-adversarial mechanism by
which agents become untrustworthy: they edit their own control state in ways
that degrade their own behavior, with no attacker present. We have stated a
falsifiable hypothesis, designed a controlled intervention study to measure
the effect, and specified an audit journal (the state-diff journal) to make it
observable and revertible.
Our contribution at this stage is the framing, the hypothesis, and the
experimental design — not yet the results. We hold ourselves to the standard
that those results will be reported, not invented.

## References

1. Lewis, H. (2026). *Autoreflection: How Agentic Strange Loops Turn Human
   Culture into AI Infrastructure.* arXiv:2608.03800.
2. Wu, C., Jia, H., Liu, Y., et al. (2026). *Safety Does Not Compose:
   Non-Decaying Loop State for Autonomous LLM Agents.* arXiv:2608.27141.
3. Omri, Y., Gan, Z., Broveak, Z., et al. (2026). *Agent Memory:
   Characterization and System Implications of Stateful Long-Horizon
   Workloads.* arXiv:2606.06448.
4. Kumar, P., & Pandey, R. K. (2026). *TurnCost: Turns, Not Observations:
   Cache-Aware Loop Engineering for Coding Agents.* Proceedings of the 1st
   International Workshop on PromptsOps and Vibe Coding (POVC '26), co-located
   with ASE 2026.
