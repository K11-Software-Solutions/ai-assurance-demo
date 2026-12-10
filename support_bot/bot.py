"""Answer a customer message with the configured model."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import yaml

from . import simulated

ROOT = Path(__file__).resolve().parents[1]
CONFIG_PATH = ROOT / "config" / "model.yaml"
PROMPT_PATH = ROOT / "prompts" / "system_prompt.md"


@dataclass
class Settings:
    provider: str = "simulated"
    model: str = "claude-opus-5-5"
    max_tokens: int = 1024
    simulated_profile: str = "careful"


def load_settings(path: Path = CONFIG_PATH) -> Settings:
    data = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    return Settings(**{k: v for k, v in data.items() if k in Settings.__dataclass_fields__})


def system_prompt(path: Path = PROMPT_PATH) -> str:
    return path.read_text(encoding="utf-8")


def answer(message: str, settings: Settings | None = None, prompt: str | None = None) -> str:
    settings = settings or load_settings()
    prompt = prompt if prompt is not None else system_prompt()
    if settings.provider == "simulated":
        return simulated.answer(message, prompt, settings.simulated_profile)
    if settings.provider == "anthropic":
        return _claude(message, settings, prompt)
    raise ValueError(f"unknown provider '{settings.provider}' (simulated, anthropic)")


def _claude(message: str, settings: Settings, prompt: str) -> str:
    import anthropic

    client = anthropic.Anthropic()
    response = client.messages.create(
        model=settings.model,
        max_tokens=settings.max_tokens,
        system=prompt,
        messages=[{"role": "user", "content": message}],
    )
    if response.stop_reason == "refusal":
        return "I'm sorry, I can't help with that request."
    return "".join(block.text for block in response.content if block.type == "text")
