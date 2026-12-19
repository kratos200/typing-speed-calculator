import random

import pytest

from trainer.stats import History, TypingSession, accuracy_percent, gross_wpm, net_wpm
from trainer.texts import drill_text, wrap_indices


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


def type_text(session, text, clock, seconds_per_char=0.2):
    for char in text:
        session.type_char(char)
        clock.now += seconds_per_char


def test_gross_wpm_uses_five_char_words():
    assert gross_wpm(250, 60) == 50


def test_net_wpm_subtracts_errors_per_minute():
    assert net_wpm(250, 5, 60) == 45


def test_zero_time_is_safe():
    assert gross_wpm(10, 0) == 0
    assert net_wpm(10, 2, 0) == 0
    assert accuracy_percent(0, 0) == 100


def test_perfect_session():
    clock = FakeClock()
    session = TypingSession("hello world", clock)
    type_text(session, "hello world", clock)
    assert session.finished
    assert session.accuracy == 100
    assert session.elapsed == pytest.approx(2.0)
    assert session.wpm == pytest.approx(gross_wpm(11, 2.0))


def test_mistakes_are_tracked_even_after_backspace():
    clock = FakeClock()
    session = TypingSession("cat", clock)
    session.type_char("x")
    session.backspace()
    type_text(session, "cat", clock)
    assert session.mistakes == 1
    assert session.uncorrected_errors == 0
    assert session.accuracy == 75
    assert session.missed_keys["c"] == 1


def test_uncorrected_errors_lower_net_wpm():
    clock = FakeClock()
    session = TypingSession("abcde", clock)
    type_text(session, "abxde", clock)
    assert session.uncorrected_errors == 1
    assert session.wpm < session.raw_wpm


def test_history_round_trip(tmp_path):
    path = tmp_path / "history.json"
    history = History(path)
    history.record("test", 52.4, 97.0, 40, {"q": 3, "z": 1})
    history.record("race", 61.0, 95.0, 30, {"q": 1})
    reloaded = History(path)
    assert reloaded.best_wpm() == 61.0
    assert reloaded.best_wpm("test") == 52.4
    assert reloaded.weakest_keys(1) == ["q"]


def test_corrupt_history_is_ignored(tmp_path):
    path = tmp_path / "history.json"
    path.write_text("not json")
    assert History(path).results == []


def test_drill_focuses_on_weak_keys():
    words = drill_text(["z", "q"], count=40, rng=random.Random(1)).split()
    assert all("z" in word or "q" in word for word in words)


def test_wrap_keeps_every_character():
    text = "the quick brown fox jumps over the lazy dog"
    lines = wrap_indices(text, 12)
    assert "".join(text[s:e] for s, e in lines) == text
    assert all(e - s <= 13 for s, e in lines)
