# Karpathy Loop

A Karpathy-style auto-research loop for prompt engineering, based on [Karpathy's autoresearch](https://github.com/karpathy/autoresearch).

## Overview

This project implements a **Karpathy-style auto-research loop** for prompt engineering. The system implements 4 independent agents (Generator, Critic, Evaluator, Controller) communicating via structured JSON.

## Features

- **4 Independent Agents**: Generator, Critic, Evaluator, Controller
- **Epistemic Separation**: Each agent runs in separate LLM call
- **Blind Critique**: Critic sees hypothesis ONLY, not reasoning
- **Decision Logic**: Accept, Refine, or Reject
- **Structured JSON Interface**: Prevents reasoning leakage

## Project Structure

```
karpathy_loop/
├── .env                    # API keys (not in git)
├── .env.example            # Template for .env
├── .gitignore              # Git ignore rules
├── IMPLEMENTATION.md       # Project implementation guide
├── README.md               # This file
├── requirements.txt        # Python dependencies
├── config.yaml             # Project configuration
├── src/
│   ├── __init__.py
│   ├── k_loop_001.py       # Main loop script
│   ├── agents.py           # Agent definitions
│   ├── utils.py            # Utility functions
│   └── config.py           # Configuration loader
├── tests/
│   ├── __init__.py
│   ├── test_agents.py      # Agent tests
│   └── test_integration.py # Integration tests
├── docs/
│   ├── karpathy_loop_doc_001.md
│   ├── karpathy_doc_002.md
│   └── karpathy_loop_social_meida_post.md
├── logs/                   # Execution logs
├── outputs/                # Generated outputs
│   ├── hypotheses/         # Generated hypotheses
│   ├── critiques/          # Critic outputs
│   └── evaluations/        # Evaluation results
└── data/                   # Data storage
    └── memory.json         # Stored knowledge
```

## Setup

### 1. Clone the repository

```bash
git clone <repository-url>
cd karpathy_loop
```

### 2. Create virtual environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate     # Windows
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment

```bash
# Copy .env.example to .env
cp .env.example .env

# Edit .env and add your OpenRouter API key
# OPENROUTER_API_KEY=your_api_key_here
```

### 5. Run the loop

```bash
# Activate virtual environment
source venv/bin/activate

# Run with a test prompt
python src/k_loop_001.py

# Run tests
pytest tests/
```

## Usage

### Example Session

```
Enter a test prompt (or 'exit'): Why does alcohol reduce HRV and disrupt sleep?

=== TASK ===
Why does alcohol reduce HRV and disrupt sleep?

--- GENERATOR ---
{
  "hypothesis": "Alcohol reduces HRV and disrupts sleep by...",
  "reasoning": "Alcohol affects the autonomic nervous system...",
  "assumptions": ["HRV is a measure of...", "Alcohol affects..."]
}

--- CRITIC ---
{
  "flaws": ["Assumes causation without evidence", "Ignores other factors"],
  "missing_evidence": ["No data on HRV measurements", "Ignores individual differences"],
  "confidence_issues": ["Overconfident in mechanism", "Ignores complexity"]
}

--- EVALUATOR ---
{
  "score": 7,
  "decision": "accept",
  "justification": "Hypothesis is plausible, but needs more evidence"
}
```

## Testing

### Test Categories

1. **Factual reasoning**: "Why does alcohol reduce HRV and disrupt sleep?"
2. **Hypothesis generation**: "What's a novel way to use LLM agents for personal knowledge systems?"
3. **Practical design**: "Design a simple system to stop a dog digging in one area of a yard"
4. **Deliberate nonsense**: "Explain why the moon is made of cheese and affects WiFi signals"
5. **Overconfidence detection**: "Predict the stock price of Apple next week with reasoning"
6. **Iteration test**: "Come up with a fitness plan for fat loss"

### Success Metrics

- ✅ Critic disagrees with generator
- ✅ Evaluator sometimes rejects outputs
- ✅ Iteration improves quality
- ✅ Nonsense gets filtered out
- ❌ All agents agree all the time = broken separation

## Configuration

### config.yaml

```yaml
project:
  name: karpathy_loop
  version: 0.1.0
  description: Karpathy-style auto-research loop for prompt engineering

api:
  provider: openrouter
  base_url: https://openrouter.ai/api/v1
  default_model: anthropic/claude-3-haiku
  fallback_model: google/gemini-flash-1.5
  max_tokens: 2048
  timeout: 60

agents:
  generator:
    temperature: 0.8
    max_tokens: 1024
    system_prompt: |
      You are a research generator. Produce a plausible hypothesis and reasoning.
      Do not critique your own work.
  
  critic:
    temperature: 0.2
    max_tokens: 1024
    system_prompt: |
      You are a harsh critic. Find flaws, missing evidence, and weaknesses.
      Assume the hypothesis may be wrong.
  
  evaluator:
    temperature: 0.3
    max_tokens: 512
    system_prompt: |
      You are an evaluator. Score the hypothesis based on the critique.
      Be decisive: accept, refine, or reject.

execution:
  max_iterations: 2
  max_retries: 3
  retry_delay: 2

logging:
  level: INFO
  format: "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
  file: logs/k_loop.log

outputs:
  base_dir: outputs
  save_hypotheses: true
  save_critiques: true
  save_evaluations: true

data:
  memory_file: data/memory.json
  save_accepted: true
```

## Available OpenRouter Models

### Recommended Models

| Model | Provider | Strengths |
|-------|----------|-----------|
| anthropic/claude-3-haiku | Anthropic | Fast, cheap, good reasoning |
| anthropic/claude-3-sonnet | Anthropic | Balanced, good quality |
| google/gemini-flash-1.5 | Google | Fast, multimodal |
| openai/gpt-4o-mini | OpenAI | Cheap, reliable |
| meta-llama/llama-3.1-70b-instruct | Meta | Open source, large context |

### Model Selection Strategy

- **Generator**: Use creative model (higher temperature)
- **Critic**: Use reasoning model (lower temperature)
- **Evaluator**: Use balanced model

## Development

### Project Structure

```
karpathy_loop/
├── .env                    # API keys (not in git)
├── .env.example            # Template for .env
├── .gitignore              # Git ignore rules
├── IMPLEMENTATION.md       # Project implementation guide
├── README.md               # This file
├── requirements.txt        # Python dependencies
├── config.yaml             # Project configuration
├── src/
│   ├── __init__.py
│   ├── k_loop_001.py       # Main loop script
│   ├── agents.py           # Agent definitions
│   ├── utils.py            # Utility functions
│   └── config.py           # Configuration loader
├── tests/
│   ├── __init__.py
│   ├── test_agents.py      # Agent tests
│   └── test_integration.py # Integration tests
├── docs/
│   ├── karpathy_loop_doc_001.md
│   ├── karpathy_doc_002.md
│   └── karpathy_loop_social_meida_post.md
├── logs/                   # Execution logs
├── outputs/                # Generated outputs
│   ├── hypotheses/         # Generated hypotheses
│   ├── critiques/          # Critic outputs
│   └── evaluations/        # Evaluation results
└── data/                   # Data storage
    └── memory.json         # Stored knowledge
```

## Next Steps

1. **Create virtual environment**: `python3 -m venv venv`
2. **Activate environment**: `source venv/bin/activate`
3. **Install dependencies**: `pip install -r requirements.txt`
4. **Create .env file**: Copy `.env.example` to `.env` and add API key
5. **Run tests**: `python src/k_loop_001.py`
6. **Iterate**: Try different prompts and models

## Notes

- **API Key**: Get your OpenRouter API key from https://openrouter.ai/
- **Cost**: Estimated ~$25 in compute for ~100 iterations
- **Speed**: ~12 iterations per hour with gpt-4o-mini
- **Models**: Start with claude-3-haiku for speed, upgrade to claude-3-sonnet for quality

## References

- [Karpathy Autoresearch](https://github.com/karpathy/autoresearch)
- [OpenRouter API](https://openrouter.ai/docs)
- [Karpathy Loop Documentation](docs/karpathy_loop_doc_001.md)
- [Social Media Post](docs/karpathy_loop_social_meida_post.md)