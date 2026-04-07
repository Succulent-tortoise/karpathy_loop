import json
from typing import Any, Dict, Optional
from src.config import config
from src.utils import call_llm, logger

class ResearchAgent:
    def __init__(self, agent_name: str):
        self.name = agent_name
        self.cfg = config.agents.get(agent_name)
        if not self.cfg:
            logger.warning(f"No specific config found for agent '{agent_name}', using defaults.")
            self.cfg = type('obj', (object,), {'temperature': 0.3, 'max_tokens': 1024, 'system_prompt': ""})

    def run(self, prompt: str, model_override: Optional[str] = None, temp_override: Optional[float] = None) -> Optional[Dict[str, Any]]:
        """Executes the agent's reasoning logic."""
        # The system prompt is usually built into the agent's identity
        # For this implementation, we'll prepend the system prompt to the user prompt
        # or handle it in call_llm if we were to refactor call_llm further.
        # For now, we'll wrap the prompt with the system instruction.

        full_prompt = f"{self.cfg.system_prompt}\n\nTask/Input:\n{prompt}"

        logger.info(f"Agent [{self.name}] is processing...")
        result = call_llm(
            prompt=full_prompt,
            model=model_override,
            temperature=temp_override if temp_override is not None else self.cfg.temperature
        )

        if result:
            logger.info(f"Agent [{self.name}] successfully completed task.")
        else:
            logger.error(f"Agent [{self.name}] failed to produce valid JSON.")

        return result

class GeneratorAgent(ResearchAgent):
    def generate(self, task: str) -> Optional[Dict[str, Any]]:
        prompt = f"""
Task:
{task}

Produce a hypothesis with reasoning.

Return JSON:
{{
  "hypothesis": "...",
  "reasoning": "...",
  "assumptions": ["...", "..."]
}}
"""
        return self.run(prompt)

class CriticAgent(ResearchAgent):
    def critique(self, hypothesis: str) -> Optional[Dict[str, Any]]:
        prompt = f"""
Analyse this hypothesis:
{hypothesis}

Find flaws, missing evidence, and weak reasoning.
Assume it may be wrong.

Return JSON:
{{
  "flaws": ["...", "..."],
  "missing_evidence": ["...", "..."],
  "confidence_issues": ["..."]
}}
"""
        return self.run(prompt)

class EvaluatorAgent(ResearchAgent):
    def evaluate(self, hypothesis: str, critique: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        prompt = f"""
Hypothesis:
{hypothesis}

Critique:
{json.dumps(critique, indent=2)}

Score the hypothesis from 0 to 10.

Return JSON:
{{
  "score": 0-10,
  "decision": "accept | refine | reject",
  "justification": "..."
}}
"""
        return self.run(prompt)
