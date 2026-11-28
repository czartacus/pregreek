from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent

ANCHOR = ["INTENT.md", "PLAN.md", "DECISIONS.md", "PARKING.md", "STATUS.md"]


@pytest.mark.parametrize("name", ANCHOR)
def test_anchor_file_present_and_not_empty(name):
    path = ROOT / "anchor" / name
    assert path.is_file()
    assert path.read_text(encoding="utf-8").strip()


def test_intent_states_a_goal():
    text = (ROOT / "anchor" / "INTENT.md").read_text(encoding="utf-8")
    assert "Goal (one sentence):" in text
    assert "Done looks like:" in text


def test_status_has_a_queue():
    text = (ROOT / "anchor" / "STATUS.md").read_text(encoding="utf-8")
    assert "Queue:" in text
    assert "Waiting for the owner:" in text


def test_task_cards_have_an_acceptance_test():
    cards = sorted((ROOT / "tasks").glob("T-*.md"))
    assert cards, "no task cards found"
    for card in cards:
        text = card.read_text(encoding="utf-8")
        assert "Acceptance test" in text, f"{card.name} has no acceptance test"
        assert "Out of bounds" in text, f"{card.name} has no out-of-bounds section"
