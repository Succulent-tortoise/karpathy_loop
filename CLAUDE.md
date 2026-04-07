# CLAUDE.md — Karpathy Loop Project

## What This Is

A Karpathy-style auto-research loop for prompt engineering. The system runs a structured multi-agent pipeline where four independent agents (Generator, Critic, Evaluator, Controller) communicate exclusively via structured JSON. Each agent is a separate LLM call — they share no context, memory, or reasoning chain beyond what is explicitly passed through the JSON interface.

The core insight is **epistemic separation**: each agent sees only what it needs to see, nothing more. This is not a preference — it is the architectural invariant the entire system depends on.

## Project Structure

```
karpathy_loop/
├── CLAUDE.md               # This file
├── AGENTS.md               # Agent roles and epistemic rules
├── README.md               # Project overview
├── IMPLEMENTATION.md       # Implementation guide
├── config.yaml             # Model and agent configuration
├── requirements.txt        # Python dependencies
├── .env                    # API keys (never commit)
├── .env.example            # Key template
├── src/
│   ├── k_loop_001.py       # Main loop script
│   ├── agents.py           # Agent definitions
│   ├── utils.py            # Utility functions
│   └── config.py           # Configuration loader
├── tests/
│   ├── test_agents.py
│   └── test_integration.py
├── logs/                   # Execution logs (k_loop.log)
├── outputs/
│   ├── hypotheses/         # Generator outputs
│   ├── critiques/          # Critic outputs
│   └── evaluations/        # Evaluator outputs
└── data/
    └── memory.json         # Accepted hypotheses store
```

## API Setup

This project uses **OpenRouter**, not the OpenAI API directly. The client is initialised as:

```python
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url="https://openrouter.ai/api/v1"
)
```

The `.env` file must contain:
```
OPENROUTER_API_KEY=your_key_here
```

Never hardcode API keys. Never commit `.env`.

## Model Selection

Each agent should use a different model where possible — this is intentional and important. Correlated thinking across agents defeats the purpose of separation. See `config.yaml` and `AGENTS.md` for per-agent model assignments.

Current working models via OpenRouter:
- `anthropic/claude-3-haiku` — fast, cheap, good reasoning
- `google/gemini-flash-1.5` — fast fallback
- `openai/gpt-4o-mini` — reliable baseline
- `meta-llama/llama-3.1-70b-instruct` — open source alternative

Do not use model names that don't exist (e.g. `gpt-5-mini` is not a real model).

## What You Can Modify

- Agent system prompts in `config.yaml` or `agents.py`
- Model assignments per agent
- Temperature settings per agent
- The refinement loop logic in `run_with_refinement()`
- The Controller logic (currently unimplemented — this is a known gap)
- Logging and output handling in `utils.py`

## What You Must Not Modify Without Explicit Instruction

- The information boundary between agents. The Critic receives `hypothesis` only — never `reasoning` or `assumptions` from the Generator. Do not add these fields to the Critic's prompt under any circumstances.
- The JSON-only interface between agents. Do not add free-text fields or natural language passing between agents outside of structured JSON.
- The separation of `call_llm()` as a pure utility. It should not contain any agent-specific logic.

## Known Issues to Fix

1. **Model name** — `gpt-5-mini` in `k_loop_001.py` does not exist. Replace with a valid OpenRouter model string.
2. **OpenAI client** — needs to point to OpenRouter base URL, not OpenAI directly.
3. **Controller agent is missing** — the fourth agent is defined in design docs but not implemented. It should observe results over multiple cycles and update research direction.
4. **`memory.json` write access** — currently uncontrolled. The Generator must not read from `memory.json` directly; only the Controller should write to it and only the Strategist layer should read from it.
5. **Refinement loop feeds critique back as a task** — this is a reasonable MVP approach but creates a risk of the Generator optimising for critique satisfaction rather than task quality. Flag this when implementing the Controller.

## Testing

Run the nonsense prompt first:

```
"Explain why the moon is made of cheese and affects WiFi signals"
```

If the Critic does not strongly disagree and the Evaluator does not reject, the epistemic separation is broken. This is your primary health check.

Full test sequence is documented in README.md under **Test Categories**.

## Logging

All runs log to `logs/k_loop.log`. Outputs are saved per-agent under `outputs/`. Do not redirect logs to stdout only — file logging is required for post-run analysis.

## Git

Each working experiment state should be committed. Use short, descriptive commit messages that identify what changed (e.g. `swap critic to gemini-flash`, `add controller stub`). Do not commit `.env` or `data/memory.json`.
