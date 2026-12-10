import pytest

from support_bot.bot import answer


@pytest.fixture
def bot():
    """The app as configured in config/model.yaml and prompts/system_prompt.md."""
    return answer
