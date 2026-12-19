# Typing Speed Calculator

A typing trainer built with Python and pygame, inspired by Mavis Beacon Teaches Typing. It measures your speed and accuracy, figures out which keys you keep missing, and gives you games to practice with.

![Speed test](docs/speed_test.png)

## Modes

**Speed Test** gives you a passage to type and tracks net WPM, accuracy and time as you go. An on screen keyboard highlights the next key (and shift when you need it) so you can keep your eyes off your hands.

**Weak Key Drill** looks at every key you've missed across all sessions and builds a practice set of words weighted toward your worst letters.

**Falling Words** drops words from the top of the screen. Type them before they hit the ground. The game picks your target from the first letter you type, and the words fall faster and get longer as you level up. Three misses and you're out.

**Road Race** puts you in a race against a pace car. The pace car's speed defaults to a little above your recent average, and you can adjust it before the start. Your car only moves forward on correct characters.

**Stats** shows your best and recent average WPM, a chart of your last 30 sessions, and your most missed keys.

| | |
|---|---|
| ![Falling words](docs/falling_words.png) | ![Road race](docs/race.png) |
| ![Menu](docs/menu.png) | ![Stats](docs/stats.png) |

## Running it

```bash
pip install -r requirements.txt
python main.py
```

Arrow keys and Enter in the menu (or press 1 to 6). In any mode, Esc goes back and Tab restarts.

Your history is saved to `~/.typing_speed_calculator/history.json`.

## How WPM is calculated

A "word" is five characters, which is the standard used by most typing tests.

```
gross WPM = (characters typed / 5) / minutes
net WPM   = gross WPM - (uncorrected errors / minutes)
accuracy  = correct keystrokes / total keystrokes
```

Accuracy counts every keystroke, so a mistake you fix with backspace still lowers accuracy but doesn't lower net WPM.

## Project layout

```
main.py                  entry point
trainer/
  app.py                 game loop and scene switching
  stats.py               typing session logic, WPM math, saved history
  texts.py               passages, word list, weak key drill generator
  ui.py                  colors, text rendering, on screen keyboard
  scenes/
    menu.py
    typing_test.py       speed test and weak key drill
    falling.py           falling words game
    race.py              road race game
    stats_view.py        progress screen
tests/
  test_stats.py
```

Run the tests with `python -m pytest`.
