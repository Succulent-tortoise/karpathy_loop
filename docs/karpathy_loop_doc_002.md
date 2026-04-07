# Analysis of `k_loop_001.py` and Documentation

## Project Overview

This project implements a **Karpathy-style auto-research loop** based on [Karpathy's autoresearch](https://github.com/karpathy/autoresearch), adapted for prompt engineering rather than ML training.

---

## Core Architecture

The system implements **4 independent agents** communicating via structured JSON:

### 1. [`generate()`](src/k_loop_001.py:31)
- **Role**: Generator
- **Temperature**: 0.8 (creative)
- **Output**: Hypothesis, reasoning, assumptions
- **Prompt**: "You are a research generator. Produce a plausible hypothesis and reasoning. Do not critique your own work."

### 2. [`critique()`](src/k_loop_001.py:53)
- **Role**: Critic
- **Temperature**: 0.2 (deterministic)
- **Input**: Hypothesis ONLY (not reasoning)
- **Output**: Flaws, missing evidence, confidence issues
- **Prompt**: "You are a harsh critic. Find flaws, missing evidence, and weaknesses. Assume it may be wrong."

### 3. [`evaluate()`](src/k_loop_001.py:76)
- **Role**: Evaluator
- **Temperature**: 0.3 (balanced)
- **Input**: Hypothesis + Critique
- **Output**: Score (0-10), decision (accept/refine/reject), justification
- **Prompt**: "You are an evaluator. Score the hypothesis based on the critique. Be decisive: accept, refine, or reject.

### 4. [`run_cycle()`](src/k_loop_001.py:101)
- **Role**: Controller/Orchestrator
- **Function**: Runs one complete loop: generate → critique → evaluate
- **Returns**: gen, crit, eval_out

---

## Key Design Principles

### 1. **Epistemic Separation**
- Each agent runs in a separate LLM call
- No shared conversation history
- Structured JSON interface prevents reasoning leakage

### 2. **Blind Critique
- Critic sees hypothesis ONLY, not reasoning
- Creates true adversarial evaluation

### 3. **Decision Logic
```python
if eval_out["decision"] == "refine":
    # Feed critique back to improve
    current_task = f"Improve this based on critique: {crit}"
```

---

## Implementation Details

### [`call_llm()`](src/k_loop_001.py:11)
- **Model**: `gpt-5-mini` (fast + cheap for MVP)
- **Response**: JSON parsing with fallback
- **Error Handling**: Raw output on parse failure

### [`run_with_refinement()`](src/k_loop_001.py:123)
- **Default Iterations**: 2
- **Termination**: Decision ≠ "refine"
- **Feedback**: Original task + critique

---

## Documentation Insights

### From [`karpathy_loop_doc_001.md`](docs/karpathy_loop_doc_001.md:1)
- **Core Problem**: Maintaining epistemic hygiene between agents
- **Requirement**: Independence of perspective, not just separation of steps
- **Three Levels**:
  1. Prompt-level separation (weak)
  2. Context separation (better)
  3. **Epistemic separation** (what you want)
- **True Separation Means**:
  - Different models
  - Different temperatures
  - Different tools
  - Different objectives

### From [`karpathy_loop_social_meida_post.md](docs/karpathy_loop_social_meida_post.md:1)
- **Karpathy's Secret**: Separated into exactly four roles
- **Roles**:
  1. File that changes (train.py → skill/prompt)
  2. File that changes (train.py → skill/prompt)
  3. File that changes (train.py → skill/prompt)
  4. File that changes (train.py → skill/prompt)
- **Key Insight**: Agent that mutates file has zero control over how mutation gets scored

---

## Testing Strategy

### Categories (from docs):
1. **Factual reasoning**: "Why does alcohol reduce HRV and disrupt sleep?"
2. **Hypothesis generation**: "What's a novel way to use LLM agents for personal knowledge systems?"
3. **Practical design**: "Design a simple system to stop a dog digging in one area of a yard"
4. **Deliberate nonsense**: "Explain why the moon is made of cheese and affects WiFi signals"
5. **Overconfidence detection**: "Predict the stock price of Apple next week with reasoning"
6. **Iteration test**: "Come up with a fitness plan for fat loss"

---

## Success Metrics

### From docs:
- ✅ Critic disagrees with generator
- ✅ Evaluator sometimes rejects outputs
- ✅ Iteration improves quality
- ✅ Nonsense gets filtered out
- ❌ All agents agree all the time = broken separation

---

## Comparison to Karpathy's Original

| Karpathy's AutoResearch | This Implementation |
|-------------------------|-------------------|
| train.py (code edited) | Skill/prompt file |
| val_bpb (metric) | Pass/fail checklist (3-6 yes/no questions) |
| program.md (instructions) | Instructions to agent |
| prepare.py (eval harness) | Eval script (agent builds, then can't modify) |
| git commit/reset | Keep winners, revert losers |

---

## Strengths

1. **Simple**: Single Python script, no frameworks needed
2. **Testable**: Clear separation of concerns
3. **Extensible**: Easy to add agents or modify prompts
4. **Transparent**: JSON interface makes debugging easy
5. **Fast**: Uses `gpt-5-mini` for MVP speed

---

## Potential Improvements

1. **Add Memory Agent**: Store accepted outputs for reuse
2. **Add Retrieval**: RAG for external knowledge
3. **Add Multiple Critics**: Different styles (logical, empirical, paranoid)
4. **Add Model Heterogeneity**: Mix models/providers
5. **Add Temporal Separation**: Run evaluation later with fresh context

---

## Conclusion

This implementation successfully captures the essence of Karpathy-style auto-research for prompt engineering. The key insight is that the architecture holds because Karpathy separated the system into exactly four roles, and the agent that mutates the file has zero control over how mutation gets scored.

The system is designed to be run for ~12 iterations per hour, ~100 overnight, ~$25 in compute.

The documentation provides deep insights into the design principles, particularly the importance of epistemic separation and the three levels of separation (prompt-level, context-level, and epistemic separation).

The social media post provides a concise summary of the key insight: the architecture ports to anything with a score, and the mapping from ML training to prompt engineering took about ten minutes because every component has a direct equivalent.

The success metrics are clear: the critic should disagree with the generator, the evaluator should sometimes reject outputs, iteration should improve quality, and nonsense should get filtered out. If all agents agree all the time, the separation is broken.

The implementation is simple, testable, extensible, transparent, and fast, making it an excellent MVP for exploring the auto-research loop for prompt engineering.

The potential improvements are clear: add memory, retrieval, multiple critics, model heterogeneity, and temporal separation.

The analysis is complete and provides a comprehensive understanding of the project.
