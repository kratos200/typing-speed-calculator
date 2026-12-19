import pygame

from ..stats import TypingSession
from ..texts import random_passage
from ..ui import (ACCENT, BG, BLUE, DIM, GOOD, PANEL, PANEL_LIGHT, TEXT, WIDTH,
                  BAD, draw_passage, draw_text, overlay, panel, stat_chip)
from .base import Scene

TRACK = pygame.Rect(40, 90, 920, 200)
PASSAGE_RECT = pygame.Rect(70, 340, 860, 160)
CAR_W = 74
MIN_PACE, MAX_PACE = 15, 150


def draw_car(surface, x, y, color):
    body = pygame.Rect(x, y, CAR_W, 26)
    cabin = pygame.Rect(x + 18, y - 14, 34, 18)
    pygame.draw.rect(surface, color, cabin, border_radius=6)
    pygame.draw.rect(surface, color, body, border_radius=8)
    pygame.draw.rect(surface, BG, (x + 24, y - 10, 22, 10), border_radius=3)
    for wheel_x in (x + 16, x + CAR_W - 16):
        pygame.draw.circle(surface, BG, (wheel_x, y + 26), 9)
        pygame.draw.circle(surface, DIM, (wheel_x, y + 26), 4)


class RaceScene(Scene):
    def __init__(self, app, pace_wpm=None):
        super().__init__(app)
        average = app.history.average_wpm()
        default = round(average / 5) * 5 + 5 if average else 30
        self.pace_wpm = max(MIN_PACE, min(MAX_PACE, pace_wpm or default))
        self.session = TypingSession(random_passage())
        self.state = "ready"
        self.countdown = 3.0
        self.race_time = 0.0
        self.won = None

    @property
    def pace_progress(self):
        chars_per_second = self.pace_wpm * 5 / 60
        return min(1.0, self.race_time * chars_per_second / len(self.session.target))

    @property
    def player_progress(self):
        return self.session.correct_chars / len(self.session.target)

    def handle(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.app.show_menu()
            elif self.state == "ready":
                if event.key == pygame.K_UP:
                    self.pace_wpm = min(MAX_PACE, self.pace_wpm + 5)
                elif event.key == pygame.K_DOWN:
                    self.pace_wpm = max(MIN_PACE, self.pace_wpm - 5)
                elif event.key == pygame.K_RETURN:
                    self.state = "countdown"
            elif self.state == "racing" and event.key == pygame.K_BACKSPACE:
                self.session.backspace()
            elif self.state == "done":
                if event.key == pygame.K_RETURN:
                    self.app.show_menu()
                elif event.key == pygame.K_TAB:
                    self.app.switch(RaceScene(self.app, self.pace_wpm))
        elif event.type == pygame.TEXTINPUT and self.state == "racing":
            for char in event.text:
                self.session.type_char(char)

    def update(self, dt):
        if self.state == "countdown":
            self.countdown -= dt
            if self.countdown <= 0:
                self.state = "racing"
        elif self.state == "racing":
            self.race_time += dt
            if self.session.finished:
                self.finish(True)
            elif self.pace_progress >= 1:
                self.finish(False)

    def finish(self, won):
        self.state = "done"
        self.won = won
        session = self.session
        if session.keystrokes:
            self.app.history.record("race", session.wpm, session.accuracy, session.elapsed, session.missed_keys, int(won))

    def draw(self, surface):
        surface.fill(BG)
        draw_text(surface, "Road Race", 30, TEXT, (40, 26))
        draw_text(surface, "Esc menu", 15, DIM, (960, 38), "topright")

        panel(surface, TRACK)
        lane_h = TRACK.height // 2
        pygame.draw.line(surface, PANEL_LIGHT, (TRACK.x + 20, TRACK.centery), (TRACK.right - 20, TRACK.centery), 2)
        finish_x = TRACK.right - 70
        for row in range(TRACK.height // 10):
            for col in range(2):
                if (row + col) % 2 == 0:
                    pygame.draw.rect(surface, TEXT, (finish_x + col * 10, TRACK.y + row * 10, 10, 10))

        start_x = TRACK.x + 110
        distance = finish_x - start_x - CAR_W + 10
        draw_text(surface, "You", 16, BLUE, (TRACK.x + 20, TRACK.y + lane_h // 2), "midleft")
        draw_text(surface, f"Pace {self.pace_wpm}", 16, ACCENT, (TRACK.x + 20, TRACK.y + lane_h + lane_h // 2), "midleft")
        draw_car(surface, start_x + distance * self.player_progress, TRACK.y + lane_h // 2 - 6, BLUE)
        draw_car(surface, start_x + distance * self.pace_progress, TRACK.y + lane_h + lane_h // 2 - 6, ACCENT)

        panel(surface, PASSAGE_RECT.inflate(40, 30))
        draw_passage(surface, self.session, PASSAGE_RECT, 24)
        stat_chip(surface, "WPM", f"{self.session.wpm:.0f}", (40, 548))
        stat_chip(surface, "Accuracy", f"{self.session.accuracy:.0f}%", (202, 548))

        if self.state == "ready":
            self.draw_ready(surface)
        elif self.state == "countdown":
            draw_text(surface, str(int(self.countdown) + 1), 90, ACCENT, TRACK.center, "center")
        elif self.state == "done":
            self.draw_result(surface)

    def draw_ready(self, surface):
        card = pygame.Rect(0, 0, 460, 130)
        card.center = TRACK.center
        panel(surface, card, PANEL_LIGHT)
        draw_text(surface, f"Pace car: {self.pace_wpm} WPM", 28, TEXT, (card.centerx, card.y + 22), "midtop")
        draw_text(surface, "Up and Down to change speed, Enter to start", 15, DIM, (card.centerx, card.y + 76), "midtop")

    def draw_result(self, surface):
        overlay(surface, 170)
        card = pygame.Rect(0, 0, 460, 210)
        card.center = (WIDTH // 2, 300)
        panel(surface, card)
        title, color = ("You win!", GOOD) if self.won else ("Pace car wins", BAD)
        draw_text(surface, title, 42, color, (card.centerx, card.y + 26), "midtop")
        summary = f"{self.session.wpm:.0f} WPM    {self.session.accuracy:.0f}% accuracy"
        draw_text(surface, summary, 20, TEXT, (card.centerx, card.y + 92), "midtop")
        draw_text(surface, "Enter menu    Tab rematch", 16, ACCENT, (card.centerx, card.bottom - 42), "midtop")
