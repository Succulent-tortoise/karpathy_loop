# Project Implementation: Karpathy Loop Test Bed

## Overview

This document outlines the project setup for the Karpathy-style auto-research loop test bed. The implementation adapts Karpathy's autoresearch architecture for prompt engineering, using OpenRouter API instead of OpenAI.

---

## 1. Directory Structure

```
karpathy_loop/
├── .env                    # API keys and secrets (not in git)
├── .env.example            # Template for .env
├── .gitignore              # Git ignore rules
├── IMPLEMENTATION.md       # This file
├── README.md               # Project documentation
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
│   ├── karpathy_loop_doc_002.md
│   └── karpathy_loop_social_meida_post.md
├── logs/                   # Execution logs
├── outputs/                # Generated outputs
│   ├── hypotheses/         # Generated hypotheses
│   ├── critiques/          # Critic outputs
│   └── evaluations/        # Evaluation results
└── data/                   # Data storage
    └── memory.json         # Stored knowledge
```

---

## 2. Virtual Environment Setup

### Create Virtual Environment

```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate  # Linux/macOS
# or
venv\Scripts\activate     # Windows

# Upgrade pip
pip install --upgrade pip
```

### Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 3. Git Repository Configuration

### Initialize Repository

```bash
git init
git add .
git commit -m "Initial commit: Karpathy loop test bed"
```

### .gitignore

```gitignore
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
env/
ENV/
.venv

# Environment
.env

# IDE
.vscode/
.idea/
*.swp
*.swo

# Logs
logs/*.log

# Outputs
outputs/*
!outputs/.gitkeep
data/memory.json

# OS
.DS_Store
Thumbs.db
```

---

## 4. Environment Configuration

### .env.example

```bash
# OpenRouter API Configuration
OPENROUTER_API_KEY=your_api_key_here
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1

# Model Configuration
DEFAULT_MODEL=anthropic/claude-3-haiku
FALLBACK_MODEL=google/gemini-flash-1.5

# Agent Temperature Settings
GENERATOR_TEMPERATURE=0.8
CRITIC_TEMPERATURE=0.2
EVALUATOR_TEMPERATURE=0.3

# Execution Settings
MAX_ITERATIONS=2
MAX_TOKENS=2048

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/k_loop.log
```

### .env (to be created by user)

```bash
# Copy .env.example to .env and fill in your values
cp .env.example .env
```

---

## 5. Project Configuration

### config.yaml

```yaml
# Project: Karpathy Loop Test Bed
# Version: 0.1.0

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

---

## 6. Python Dependencies

### requirements.txt

```txt
# Core
openai>=1.0.0
python-dotenv>=1.0.0
pyyaml>=6.0

# Utilities
requests>=2.31.0
colorama>=0.4.6

# Testing (optional)
pytest>=7.4.0
pytest-cov>=4.1.0

# Development (optional)
black>=23.0.0
flake8>=6.0.0
mypy>=1.5.0
```

---

## 7. Script Updates for OpenRouter

### Changes to k_loop_001.py

The script needs to be updated to use OpenRouter instead of OpenAI:

1. **Import OpenRouter client**
2. **Set base URL to OpenRouter**
3. **Add model selection**
4. **Update API key handling**

### Updated call_llm() function

```python
import os
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    api_key=os.getenv("OPENROUTER_API_KEY"),
    base_url=os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1")
)

MODEL = os.getenv("DEFAULT_MODEL", "anthropic/claude-3-haiku")

def call_llm(prompt, temperature=0.3):
    response = client.chat.completions.create(
        model=MODEL,
        temperature=temperature,
        messages=[
            {"role": "system", "content": "You must return valid JSON only."},
            {"role": "user", "content": prompt}
        ]
    )
    content = response.choices[0].message.content
    try:
        return json.loads(content)
    except:
        print("⚠️ JSON parse failed. Raw output:\n", content)
        return None
```

---

## 8. Available OpenRouter Models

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

---

## 9. Testing Strategy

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

---

## 10. Execution Commands

### Run the Loop

```bash
# Activate virtual environment
source venv/bin/activate

# Run with a test prompt
python src/k_loop_001.py

# Run tests
pytest tests/
```

### Example Session

```
Enter a test prompt (or 'exit'): Why does alcohol reduce HRV and disrupt sleep?

=== TASK ===
Why does alcohol reduce HRV and disrupt sleep?

--- GENERATOR ---
{
  "hypothesis": "...",
  "reasoning": "...",
  "assumptions": [...]
}

--- CRITIC ---
{
  "flaws": [...],
  "missing_evidence": [...],
  "confidence_issues": [...]
}

--- EVALUATOR ---
{
  "score": 7,
  "decision": "accept",
  "justification": "..."
}
```

---

## 11. Project Structure Summary

```
karpathy_loop/
├── .env                    # API keys (not in git)
├── .env.example            # Template
├── .gitignore              # Git ignore
├── IMPLEMENTATION.md       # This file
├── README.md               # Documentation
├── requirements.txt        # Dependencies
├── config.yaml             # Configuration
├── src/
│   ├── __init__.py
│   ├── k_loop_001.py       # Main script
│   ├── agents.py           # Agent definitions
│   ├── utils.py            # Utilities
│   └── config.py           # Config loader
├── tests/
│   ├── __init__.py
│   ├── test_agents.py
│   └── test_integration.py
├── docs/
│   ├── karpathy_loop_doc_001.md
│   ├── karpathy_loop_doc_002.md
│   └── karpathy_loop_social_meida_post.md
├── logs/
├── outputs/
│   ├── hypotheses/
│   ├── critiques/
│   └── evaluations/
└── data/
    └── memory.json
```

---

## 12. Next Steps

1. **Create virtual environment**: `python3 -m venv venv`
2. **Activate environment**: `source venv/bin/activate`
3. **Install dependencies**: `pip install -r requirements.txt`
4. **Create .env file**: Copy `.env.example` to `.env` and add API key
5. **Run tests**: `python src/k_loop_001.py`
6. **Iterate**: Try different prompts and models

---

## 13. Notes

- **API Key**: Get your OpenRouter API key from https://openrouter.ai/
- **Cost**: Estimated ~$25 in compute for ~100 iterations
- **Speed**: ~12 iterations per hour with gpt-4o-mini
- **Models**: Start with claude-3-haiku for speed, upgrade to claude-3-sonnet for quality

---

## 14. References

- [Karpathy Autoresearch](https://github.com/karpathy/autoresearch)
- [OpenRouter API](https://openrouter.ai/docs)
- [Karpathy Loop Documentation](docs/karpathy_loop_doc_001.md)
- [Social Media Post](docs/karpathy_loop_social_meida_post.md)
