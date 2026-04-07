import json
import logging
import sys
from typing import Any, Dict, Optional
from openai import OpenAI
from src.config import config

def setup_logging():
    """Sets up logging based on the configuration."""
    logging.basicConfig(
        level=getattr(logging, config.log_level.upper(), logging.INFO),
        format=config.logging_format if hasattr(config, 'logging_format') else "%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        handlers=[
            logging.FileHandler(config.log_file),
            logging.StreamHandler(sys.stdout)
        ]
    )
    return logging.getLogger("karpathy_loop")

logger = setup_logging()

# Initialize the client once
client = OpenAI(
    api_key=config.api_key,
    base_url=config.base_url
)

def call_llm(
    prompt: str,
    model: Optional[str] = None,
    temperature: Optional[float] = None
) -> Optional[Dict[str, Any]]:
    """
    Calls the LLM via OpenRouter/OpenAI client.

    Args:
        prompt: The user prompt.
        model: Optional model override.
        temperature: Optional temperature override.

    Returns:
        Parsed JSON dictionary or None if failed.
    """
    target_model = model or config.default_model
    target_temp = temperature if temperature is not None else 0.3

    try:
        logger.debug(f"Calling LLM: model={target_model}, temp={target_temp}")
        response = client.chat.completions.create(
            model=target_model,
            temperature=target_temp,
            messages=[
                {"role": "system", "content": "You must return valid JSON only."},
                {"role": "user", "content": prompt}
            ]
        )
        content = response.choices[0].message.content

        # Basic cleaning in case model returns markdown code blocks
        if content.startswith("```json"):
            content = content.replace("```json", "", 1).rsplit("```", 1)[0].strip()
        elif content.startswith("```"):
            content = content.replace("```", "", 1).rsplit("```", 1)[0].strip()

        return json.loads(content)
    except json.JSONDecodeError as e:
        logger.error(f"⚠️ JSON parse failed for model {target_model}. Error: {e}")
        logger.error(f"Raw output: {content}")
        return None
    except Exception as e:
        logger.error(f"❌ LLM call failed: {e}")
        return None

# Re-configure logging format for better compatibility with the existing config.yaml
# Since I didn't add 'logging_format' to the dataclass in config.py yet,
# I'll just use a sensible default or I can update config.py.
# Let's update config.py first to be clean.
