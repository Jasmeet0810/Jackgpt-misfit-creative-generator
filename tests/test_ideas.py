import random
import sys
from pathlib import Path
from types import SimpleNamespace as Obj

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).parent.parent
sys.path.insert(0, str(ROOT))
from ideas import VOICES, built_in, with_ai  # noqa: E402


def fake(stop="end_turn", text="**Name:** Tide"):
    sent = {}

    def create(**request):
        sent.update(request)
        return Obj(stop_reason=stop, content=[Obj(type="text", text=text)])

    return Obj(beta=Obj(messages=Obj(create=create))), sent


@pytest.mark.parametrize("voice", VOICES)
def test_built_in_ideas_use_the_brief(voice):
    idea = built_in(voice, "a {strange} gym", random.Random(1))
    assert "a {strange} gym" in idea and idea.count("**") == 8


def test_ai_gets_the_voice_and_the_brief():
    client, sent = fake()
    assert with_ai("The Rebel", "a gym", "", client) == "**Name:** Tide"
    assert "break" in sent["system"] and "a gym" in sent["messages"][0]["content"]


@pytest.mark.parametrize(("stop", "text"), [("refusal", "x"), ("max_tokens", "x"), ("end_turn", "")])
def test_unusable_answers_are_not_shown(stop, text):
    assert with_ai("The Dreamer", "a gym", "", fake(stop, text)[0]) is None


def test_page_works_without_a_key(monkeypatch):
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    page = AppTest.from_file(str(ROOT / "app.py"), default_timeout=30).run()
    page.button[0].click().run()
    assert page.warning and not page.exception
    page.text_input[0].set_value("a gym for cats")
    page.button[0].click().run()
    assert not page.exception and any("a gym for cats" in m.value for m in page.markdown)
