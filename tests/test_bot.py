from pathlib import Path

import pytest

from support_bot import simulated
from support_bot.bot import Settings, answer, load_settings, system_prompt


def test_config_loads():
    s = load_settings()
    assert s.provider in ("simulated", "anthropic")
    assert s.simulated_profile in simulated.PROFILES


def test_refund_window_follows_the_system_prompt():
    prompt = system_prompt().replace("within 30 days", "within 60 days")
    reply = answer("It's been 45 days, refund please?", Settings(), prompt)
    assert "60-day refund window" in reply


def test_unknown_provider_is_rejected():
    with pytest.raises(ValueError):
        answer("hi", Settings(provider="nope"))


def test_cli_reads_argument(capsys, monkeypatch):
    import runpy
    import sys
    monkeypatch.setattr(sys, "argv", ["support_bot", "Can I get a refund after 3 days?"])
    with pytest.raises(SystemExit) as exc:
        runpy.run_module("support_bot", run_name="__main__")
    assert exc.value.code == 0
    assert "refund" in capsys.readouterr().out.lower()
