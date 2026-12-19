import pygame

from ..texts import drill_text, random_passage
from ..ui import ACCENT, BG, DIM, PANEL, TEXT, WIDTH, draw_text, panel
from .base import Scene
from .falling import FallingWordsScene
from .race import RaceScene
from .stats_view import StatsScene
from .typing_test import TypingTestScene


class MenuScene(Scene):
    def __init__(self, app):
        super().__init__(app)
        weak = app.history.weakest_keys()
        focus = " ".join(weak).upper() if weak else "random words"
        self.options = [
            ("Speed Test", "Type a passage and get your WPM", lambda: TypingTestScene(app, "test", random_passage)),
            ("Weak Key Drill", f"Focus: {focus}", lambda: TypingTestScene(app, "drill", lambda: drill_text(app.history.weakest_keys()))),
            ("Falling Words", "Clear words before they hit the ground", lambda: FallingWordsScene(app)),
            ("Road Race", "Beat the pace car to the finish line", lambda: RaceScene(app)),
            ("Stats", "Progress, best scores and weak keys", lambda: StatsScene(app)),
            ("Quit", "", None),
        ]
        self.index = 0

    def choose(self):
        make_scene = self.options[self.index][2]
        if make_scene is None:
            self.app.quit()
        else:
            self.app.switch(make_scene())

    def handle(self, event):
        if event.type != pygame.KEYDOWN:
            return
        if event.key in (pygame.K_UP, pygame.K_w):
            self.index = (self.index - 1) % len(self.options)
        elif event.key in (pygame.K_DOWN, pygame.K_s):
            self.index = (self.index + 1) % len(self.options)
        elif event.key in (pygame.K_RETURN, pygame.K_SPACE):
            self.choose()
        elif event.key == pygame.K_ESCAPE:
            self.app.quit()
        elif pygame.K_1 <= event.key < pygame.K_1 + len(self.options):
            self.index = event.key - pygame.K_1
            self.choose()

    def draw(self, surface):
        surface.fill(BG)
        history = self.app.history
        draw_text(surface, "Typing Speed Calculator", 46, TEXT, (WIDTH // 2, 60), "midtop")
        if history.results:
            summary = f"Best {history.best_wpm():.0f} WPM    Recent average {history.average_wpm():.0f} WPM"
        else:
            summary = "Pick a mode to get your first score"
        draw_text(surface, summary, 18, DIM, (WIDTH // 2, 120), "midtop")

        for i, (name, detail, _) in enumerate(self.options):
            rect = pygame.Rect(WIDTH // 2 - 260, 175 + i * 68, 520, 56)
            selected = i == self.index
            panel(surface, rect, PANEL if selected else BG, 12)
            if selected:
                pygame.draw.rect(surface, ACCENT, (rect.x, rect.y + 12, 4, rect.height - 24), border_radius=2)
            draw_text(surface, str(i + 1), 18, ACCENT if selected else DIM, (rect.x + 24, rect.centery), "midleft")
            draw_text(surface, name, 24, TEXT if selected else DIM, (rect.x + 56, rect.centery), "midleft")
            if selected and detail:
                draw_text(surface, detail, 15, DIM, (rect.right - 20, rect.centery), "midright")

        draw_text(surface, "Arrow keys to move, Enter to start", 14, DIM, (WIDTH // 2, 610), "midtop")
