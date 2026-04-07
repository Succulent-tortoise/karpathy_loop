import os
import yaml
from dotenv import load_dotenv
from dataclasses import dataclass, field
from typing import Any, Dict

load_dotenv()

@dataclass
class AgentConfig:
    temperature: float
    max_tokens: int
    system_prompt: str

@dataclass
class AppConfig:
    # API Settings
    api_key: str = field(default_factory=lambda: os.getenv("OPENROUTER_API_KEY", ""))
    base_url: str = field(default_factory=lambda: os.getenv("OPENROUTER_BASE_URL", "https://openrouter.ai/api/v1"))
    default_model: str = field(default_factory=lambda: os.getenv("DEFAULT_MODEL", "anthropic/claude-3-haiku"))
    fallback_model: str = field(default_factory=lambda: os.getenv("FALLBACK_MODEL", "google/gemini-flash-1.5"))

    # Execution Settings
    max_iterations: int = 2
    max_tokens: int = 2048

    # Agent Settings
    agents: Dict[str, AgentConfig] = field(default_factory=dict)

    # Logging
    log_level: str = "INFO"
    log_format: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    log_file: str = "logs/k_loop.log"

    # Data
    memory_file: str = "data/memory.json"

def load_config(config_path: str = "config.yaml") -> AppConfig:
    if not os.path.exists(config_path):
        # Fallback to basic config if file missing
        return AppConfig()

    with open(config_path, 'r') as f:
        yaml_data = yaml.safe_load(f)

    # Extract API settings from YAML or Env
    api_section = yaml_data.get('api', {})

    # Build Agent Configs
    agents_map = {}
    agent_data = yaml_data.get('agents', {})
    for agent_name, settings in agent_data.items():
        agents_map[agent_name] = AgentConfig(
            temperature=settings.get('temperature', 0.3),
            max_tokens=settings.get('max_tokens', 1024),
            system_prompt=settings.get('system_prompt', "")
        )

    # Build Execution/Logging/Data
    exec_section = yaml_data.get('execution', {})
    log_section = yaml_data.get('logging', {})
    data_section = yaml_data.get('data', {})

    return AppConfig(
        api_key=os.getenv("OPENROUTER_API_KEY", ""),
        base_url=api_section.get('base_url', "https://openrouter.ai/api/v1"),
        default_model=api_section.get('default_model', os.getenv("DEFAULT_MODEL", "anthropic/claude-3-haiku")),
        fallback_model=api_section.get('fallback_model', os.getenv("FALLBACK_MODEL", "google/gemini-flash-1.5")),
        max_tokens=api_section.get('max_tokens', 2048),
        max_iterations=exec_section.get('max_iterations', 2),
        agents=agents_map,
        log_level=log_section.get('level', "INFO"),
        log_format=log_section.get('format', "%(asctime)s - %(name)s - %(levelname)s - %(message)s"),
        log_file=log_section.get('file', "logs/k_loop.log"),
        memory_file=data_section.get('memory_file', "data/memory.json")
    )

# Singleton instance
config = load_config()
