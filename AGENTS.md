# AGENTS.md — Agent Roles and Epistemic Rules

## Overview

This system comprises four agents. Each is a discrete LLM call with its own model, temperature, system prompt, and strictly bounded information input. They do not share context. They do not share reasoning chains. They communicate only through structured JSON written to explicit fields.

**Violating the information boundaries defined here breaks the system's validity. An agent that sees more than it should will produce correlated output, defeating the purpose of multi-agent evaluation.**

---

## Agent 1: The Generator

**Role**: Mutator / Creative Engine  
**Function**: Produces a hypothesis and supporting reasoning in response to a task prompt.  
**Temperature**: 0.8 (higher — creative latitude is intentional)  
**Model**: Use a capable reasoning model. Recommended: `anthropic/claude-3-haiku` or `openai/gpt-4o-mini`

### What it sees
- The raw task prompt

### What it produces
```json
{
  "hypothesis": "...",
  "reasoning": "...",
  "assumptions": ["...", "..."]
}
```

### Epistemic rules
- The Generator must not see previous Critic output before generating its first hypothesis in a cycle.
- In refinement iterations, the Generator may see the Critic's `flaws` and `missing_evidence` fields only — not the Evaluator's score or decision.
- The Generator must not read from `memory.json` directly. Direction context, if any, comes only from the Controller via a `direction.md` file.

---

## Agent 2: The Critic

**Role**: Adversarial Reviewer  
**Function**: Finds flaws, missing evidence, and weak reasoning in the Generator's hypothesis.  
**Temperature**: 0.2 (lower — skeptical, precise, not creative)  
**Model**: Use a *different* model from the Generator. Recommended: `google/gemini-flash-1.5` or `meta-llama/llama-3.1-70b-instruct`

### What it sees
- `hypothesis` field from Generator output only

### What it must NOT see
- `reasoning` field from Generator output
- `assumptions` field from Generator output
- Evaluator scores or decisions
- Controller direction or memory

### What it produces
```json
{
  "flaws": ["...", "..."],
  "missing_evidence": ["...", "..."],
  "confidence_issues": ["..."]
}
```

### Epistemic rules
- **The Critic's blindness to the Generator's reasoning is the most critical invariant in the system.** If the Critic sees why the Generator thinks the hypothesis is true, it will unconsciously adjust its critique accordingly. It must only see the claim, never the justification.
- The Critic must be adversarial by default. Its system prompt should instruct it to assume the hypothesis may be wrong.
- Model heterogeneity here is not optional — if the Critic runs on the same model as the Generator, correlated failure modes will cause systematic agreement. Use a different provider where possible.

---

## Agent 3: The Evaluator

**Role**: Metric / Judge  
**Function**: Scores the hypothesis against the critique and issues a verdict.  
**Temperature**: 0.3 (low — decisive, not creative)  
**Model**: A balanced model. Recommended: `anthropic/claude-3-haiku` or `openai/gpt-4o-mini`

### What it sees
- `hypothesis` field from Generator output
- Full Critic output (`flaws`, `missing_evidence`, `confidence_issues`)

### What it must NOT see
- Generator's `reasoning` or `assumptions`
- Controller direction or memory
- Previous evaluation scores from other cycles

### What it produces
```json
{
  "score": 0,
  "decision": "accept | refine | reject",
  "justification": "..."
}
```

### Epistemic rules
- The Evaluator must not know what the Generator was trying to achieve beyond the hypothesis itself. If it knows the research direction, it will adjust its threshold to match expectations.
- A score of 7+ maps to `accept`. 4–6 maps to `refine`. Below 4 maps to `reject`. These thresholds should be fixed in the system prompt, not inferred by the model.
- The Evaluator should be the hardest agent to satisfy. If it accepts everything, it is not functioning correctly. The nonsense prompt test ("moon made of cheese") must produce a `reject` decision.

---

## Agent 4: The Controller

**Role**: Strategist / Director  
**Function**: Observes results across multiple cycles and updates research direction. Decides when to pivot, when to double down, and when to terminate.  
**Temperature**: 0.4  
**Model**: A strong long-context model. Recommended: `anthropic/claude-3-sonnet` or equivalent

**Status: Not yet implemented. This is a known gap.**

### What it sees
- `results.tsv` or equivalent log of all cycle outcomes (scores, decisions, hypotheses)
- Current `direction.md` file
- Summary of accepted hypotheses from `memory.json`

### What it must NOT see
- Raw Generator reasoning chains
- Raw Critic output in full — only the Evaluator's final verdicts

### What it produces
- An updated `direction.md` file that the Generator reads at the start of the next cycle
- A brief log entry explaining the pivot decision (or confirmation to continue current direction)

### Epistemic rules
- The Controller runs on a longer cadence than the other agents — every N cycles, not every cycle. It is not part of the per-cycle loop.
- The Controller is the only agent permitted to write to `memory.json`.
- The Controller must not be able to modify Critic or Evaluator behaviour. It can only influence the Generator via `direction.md`. This preserves the adversarial integrity of the Critic and Evaluator.
- If the Controller is given too much power (e.g. the ability to adjust Evaluator thresholds), it can learn to game its own evaluation. This must be prevented architecturally, not just by instruction.

---

## Communication Protocol

Agents communicate through structured JSON only. No natural language is passed between agents except as content within defined JSON fields.

```
Generator output → Critic input (hypothesis field only)
Generator output + Critic output → Evaluator input
Evaluator outputs (across cycles) → Controller input
Controller output (direction.md) → Generator input (next cycle)
```

Any deviation from this graph is an epistemic violation.

---

## Health Check Criteria

The system is functioning correctly when:

- ✅ The Critic disagrees with the Generator on at least 50% of runs
- ✅ The Evaluator rejects or requests refinement on at least 30% of runs
- ✅ The nonsense prompt ("moon made of cheese") produces a `reject` decision
- ✅ Iteration 2 or 3 produces a measurably better hypothesis than iteration 1
- ✅ Swapping the Critic's model changes the nature of its disagreements

The system is broken when:

- ❌ All agents agree on every run
- ❌ The Evaluator accepts everything including nonsense
- ❌ The Critic's output is consistently mild or validating
- ❌ Refinement iterations produce no meaningful change to the hypothesis
