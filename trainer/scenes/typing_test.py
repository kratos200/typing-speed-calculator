import pygame

from ..stats import TypingSession
from ..ui import (ACCENT, BG, DIM, GOOD, PANEL, TEXT, WIDTH, draw_keyboard,
                  draw_passage, draw_text, format_time, overlay, panel,
                  stat_chip)
from .base import MODE_NAMES, Scene

PASSAGE_RECT = pygame.Rect(60, 160, 880, 175)


class TypingTestScene(Scene):
    def __init__(self, app, mode, make_text):
        super().__init__(app)
        self.mode = mode
        self.make_text = make_text
        self.session = TypingSession(make_text())
        self.previous_best = app.history.best_wpm(mode)
        self.saved = False

    def restart(self):
        self.app.switch(TypingTestScene(self.app, self.mode, self.make_text))

    def handle(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.app.show_menu()
            elif event.key == pygame.K_TAB:
                self.restart()
            elif event.key == pygame.K_RETURN and self.session.finished:
                self.app.show_menu()
            elif event.key == pygame.K_BACKSPACE:
                self.session.backspace()
        elif event.type == pygame.TEXTINPUT:
            for char in event.text:
                self.session.type_char(char)

    def update(self, dt):
        session = self.session
        if session.finished and not self.saved:
            self.saved = True
            self.app.history.record(self.mode, session.wpm, session.accuracy, session.elapsed, session.missed_keys)

    def draw(self, surface):
        session = self.session
        surface.fill(BG)
        draw_text(surface, MODE_NAMES[self.mode], 30, TEXT, (60, 28))
        draw_text(surface, "Esc menu    Tab new text", 15, DIM, (940, 40), "topright")

        stat_chip(surface, "WPM", f"{session.wpm:.0f}", (60, 74))
        stat_chip(surface, "Accuracy", f"{session.accuracy:.0f}%", (222, 74))
        stat_chip(surface, "Time", format_time(session.elapsed), (384, 74))
        progress = len(session.typed) / len(session.target)
        stat_chip(surface, "Progress", f"{progress:.0%}", (546, 74))

        panel(surface, PASSAGE_RECT.inflate(40, 30))
        draw_passage(surface, session, PASSAGE_RECT)
        draw_keyboard(surface, WIDTH // 2, 384, session.next_char)

        if not session.typed:
            draw_text(surface, "Start typing whenever you're ready", 16, DIM, (WIDTH // 2, 364), "center")

        if session.finished:
            self.draw_results(surface)

    def draw_results(self, surface):
        session = self.session
        overlay(surface, 150)
        card = pygame.Rect(0, 0, 520, 250)
        card.center = (WIDTH // 2, 300)
        pygame.draw.rect(surface, ACCENT, card.inflate(4, 4), border_radius=16)
        panel(surface, card, PANEL, 14)
        draw_text(surface, f"{session.wpm:.0f} WPM", 56, TEXT, (card.centerx, card.y + 30), "midtop")
        details = f"{session.accuracy:.0f}% accuracy    {format_time(session.elapsed)}    raw {session.raw_wpm:.0f}"
        draw_text(surface, details, 18, DIM, (card.centerx, card.y + 110), "midtop")
        if session.wpm > self.previous_best:
            draw_text(surface, "New personal best!", 20, GOOD, (card.centerx, card.y + 148), "midtop")
        draw_text(surface, "Enter menu    Tab try again", 16, ACCENT, (card.centerx, card.bottom - 40), "midtop")
