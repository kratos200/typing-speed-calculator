import json
import time
from collections import Counter
from dataclasses import asdict, dataclass
from datetime import datetime
from pathlib import Path

DATA_PATH = Path.home() / ".typing_speed_calculator" / "history.json"


def gross_wpm(chars, seconds):
    if seconds <= 0:
        return 0.0
    return (chars / 5) / (seconds / 60)


def net_wpm(chars, errors, seconds):
    if seconds <= 0:
        return 0.0
    return max(0.0, gross_wpm(chars, seconds) - errors / (seconds / 60))


def accuracy_percent(correct, total):
    if total == 0:
        return 100.0
    return 100 * correct / total


class TypingSession:
    def __init__(self, target, clock=time.monotonic):
        self.target = target
        self.typed = []
        self.keystrokes = 0
        self.mistakes = 0
        self.missed_keys = Counter()
        self.clock = clock
        self.started_at = None
        self.finished_at = None

    def type_char(self, char):
        if self.finished or len(self.typed) >= len(self.target):
            return
        if self.started_at is None:
            self.started_at = self.clock()
        expected = self.target[len(self.typed)]
        self.keystrokes += 1
        if char != expected:
            self.mistakes += 1
            self.missed_keys[expected.lower()] += 1
        self.typed.append(char)
        if len(self.typed) == len(self.target):
            self.finished_at = self.clock()

    def backspace(self):
        if self.typed and not self.finished:
            self.typed.pop()

    @property
    def finished(self):
        return self.finished_at is not None

    @property
    def elapsed(self):
        if self.started_at is None:
            return 0.0
        end = self.finished_at if self.finished else self.clock()
        return end - self.started_at

    @property
    def correct_chars(self):
        return sum(1 for typed, expected in zip(self.typed, self.target) if typed == expected)

    @property
    def uncorrected_errors(self):
        return len(self.typed) - self.correct_chars

    @property
    def next_char(self):
        if self.finished:
            return None
        return self.target[len(self.typed)]

    @property
    def wpm(self):
        return net_wpm(len(self.typed), self.uncorrected_errors, self.elapsed)

    @property
    def raw_wpm(self):
        return gross_wpm(len(self.typed), self.elapsed)

    @property
    def accuracy(self):
        return accuracy_percent(self.keystrokes - self.mistakes, self.keystrokes)


@dataclass
class Result:
    mode: str
    wpm: float
    accuracy: float
    seconds: float
    date: str
    score: int = 0


class History:
    def __init__(self, path=DATA_PATH):
        self.path = Path(path)
        self.results = []
        self.missed_keys = Counter()
        self.load()

    def load(self):
        if not self.path.exists():
            return
        try:
            data = json.loads(self.path.read_text())
            self.results = [Result(**item) for item in data.get("results", [])]
            self.missed_keys = Counter(data.get("missed_keys", {}))
        except (OSError, ValueError, TypeError):
            self.results, self.missed_keys = [], Counter()

    def save(self):
        data = {
            "results": [asdict(result) for result in self.results],
            "missed_keys": dict(self.missed_keys),
        }
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(data, indent=2))
        except OSError:
            pass

    def record(self, mode, wpm, accuracy, seconds, missed_keys=None, score=0):
        result = Result(
            mode=mode,
            wpm=round(wpm, 1),
            accuracy=round(accuracy, 1),
            seconds=round(seconds, 1),
            date=datetime.now().isoformat(timespec="minutes"),
            score=score,
        )
        self.results.append(result)
        if missed_keys:
            self.missed_keys.update(missed_keys)
        self.save()
        return result

    def filtered(self, mode=None):
        return [r for r in self.results if mode is None or r.mode == mode]

    def best_wpm(self, mode=None):
        return max((r.wpm for r in self.filtered(mode)), default=0.0)

    def average_wpm(self, last=10, mode=None):
        recent = self.filtered(mode)[-last:]
        if not recent:
            return 0.0
        return sum(r.wpm for r in recent) / len(recent)

    def weakest_keys(self, count=5):
        keys = [key for key, _ in self.missed_keys.most_common() if key.strip()]
        return keys[:count]
