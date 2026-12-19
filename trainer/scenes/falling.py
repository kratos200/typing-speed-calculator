import random

import pygame

from ..stats import accuracy_percent, gross_wpm
from ..texts import WORDS
from ..ui import (ACCENT, BAD, BG, DIM, PANEL, TEXT, WIDTH, HEIGHT, draw_text,
                  font, overlay, panel, stat_chip)
from .base import Scene

GROUND = HEIGHT - 100
WORD_SIZE = 28
LEVEL_EVERY = 8


class FallingWord:
    def __init__(self, text, x, speed):
        self.text = text
        self.x = x
        self.y = 90.0
        self.speed = speed


class FallingWordsScene(Scene):
    def __init__(self, app, rng=random):
        super().__init__(app)
        self.rng = rng
        self.words = []
        self.target = None
        self.typed = ""
        self.score = 0
        self.lives = 3
        self.cleared = 0
        self.spawn_timer = 0.0
        self.elapsed = 0.0
        self.chars = 0
        self.keystrokes = 0
        self.mistakes = 0
        self.over = False

    @property
    def level(self):
        return 1 + self.cleared // LEVEL_EVERY

    @property
    def spawn_interval(self):
        return max(0.7, 2.4 - 0.2 * (self.level - 1))

    @property
    def wpm(self):
        return gross_wpm(self.chars, self.elapsed)

    @property
    def accuracy(self):
        return accuracy_percent(self.keystrokes - self.mistakes, self.keystrokes)

    def spawn(self):
        max_len = min(3 + self.level, 10)
        options = [word for word in WORDS if len(word) <= max_len]
        taken = {word.text[0] for word in self.words}
        text = self.rng.choice([w for w in options if w[0] not in taken] or options)
        width = font(WORD_SIZE, mono=True).size(text)[0]
        x = self.rng.randint(30, WIDTH - width - 30)
        speed = 28 + 9 * self.level + self.rng.uniform(-5, 5)
        self.words.append(FallingWord(text, x, speed))

    def handle(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.app.show_menu()
            elif self.over and event.key == pygame.K_RETURN:
                self.app.show_menu()
            elif self.over and event.key == pygame.K_TAB:
                self.app.switch(FallingWordsScene(self.app))
            elif event.key == pygame.K_BACKSPACE and not self.over:
                self.typed = self.typed[:-1]
                if not self.typed:
                    self.target = None
        elif event.type == pygame.TEXTINPUT and not self.over:
            for char in event.text:
                self.type_char(char)

    def type_char(self, char):
        if char == " ":
            return
        self.keystrokes += 1
        attempt = self.typed + char
        if self.target is None:
            matches = [word for word in self.words if word.text.startswith(attempt)]
            if not matches:
                self.mistakes += 1
                return
            self.target = max(matches, key=lambda word: word.y)
        elif not self.target.text.startswith(attempt):
            self.mistakes += 1
            return
        self.typed = attempt
        if self.typed == self.target.text:
            self.clear_target()

    def clear_target(self):
        word = self.target
        self.words.remove(word)
        self.score += len(word.text) * 10 * self.level
        self.chars += len(word.text) + 1
        self.cleared += 1
        self.target = None
        self.typed = ""

    def update(self, dt):
        if self.over:
            return
        self.elapsed += dt
        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            self.spawn()
            self.spawn_timer = self.spawn_interval
        for word in list(self.words):
            word.y += word.speed * dt
            if word.y >= GROUND - 34:
                self.words.remove(word)
                self.lives -= 1
                if word is self.target:
                    self.target = None
                    self.typed = ""
        if self.lives <= 0:
            self.end()

    def end(self):
        self.over = True
        self.app.history.record("falling", self.wpm, self.accuracy, self.elapsed, score=self.score)

    def draw(self, surface):
        surface.fill(BG)
        stat_chip(surface, "Score", str(self.score), (30, 16), 140)
        stat_chip(surface, "Level", str(self.level), (180, 16), 110)
        stat_chip(surface, "WPM", f"{self.wpm:.0f}", (300, 16), 110)
        for i in range(3):
            color = BAD if i < self.lives else PANEL
            pygame.draw.circle(surface, color, (WIDTH - 50 - i * 34, 43), 12)

        pygame.draw.rect(surface, PANEL, (0, GROUND, WIDTH, HEIGHT - GROUND))
        pygame.draw.line(surface, ACCENT, (0, GROUND), (WIDTH, GROUND), 2)

        for word in self.words:
            done = self.typed if word is self.target else ""
            rect = draw_text(surface, done, WORD_SIZE, ACCENT, (word.x, word.y), mono=True) if done else None
            x = rect.right if rect else word.x
            draw_text(surface, word.text[len(done):], WORD_SIZE, TEXT, (x, word.y), mono=True)

        prompt = self.typed or "type a word"
        draw_text(surface, prompt, 26, ACCENT if self.typed else DIM, (WIDTH // 2, GROUND + 50), "center", mono=True)

        if self.over:
            self.draw_game_over(surface)

    def draw_game_over(self, surface):
        overlay(surface)
        card = pygame.Rect(0, 0, 480, 240)
        card.center = (WIDTH // 2, HEIGHT // 2)
        panel(surface, card)
        draw_text(surface, "Game over", 44, TEXT, (card.centerx, card.y + 28), "midtop")
        draw_text(surface, f"Score {self.score}    Level {self.level}", 22, ACCENT, (card.centerx, card.y + 96), "midtop")
        draw_text(surface, f"{self.wpm:.0f} WPM    {self.accuracy:.0f}% accuracy    {self.cleared} words", 17, DIM, (card.centerx, card.y + 134), "midtop")
        draw_text(surface, "Enter menu    Tab play again", 16, ACCENT, (card.centerx, card.bottom - 44), "midtop")
