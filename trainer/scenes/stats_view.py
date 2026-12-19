import pygame

from ..ui import (ACCENT, BAD, BG, DIM, PANEL, PANEL_LIGHT, TEXT, draw_text,
                  panel)
from .base import MODE_NAMES, Scene

CHART = pygame.Rect(440, 110, 520, 250)


class StatsScene(Scene):
    def handle(self, event):
        if event.type == pygame.KEYDOWN and event.key in (pygame.K_ESCAPE, pygame.K_RETURN):
            self.app.show_menu()

    def draw(self, surface):
        history = self.app.history
        surface.fill(BG)
        draw_text(surface, "Your Stats", 30, TEXT, (40, 26))
        draw_text(surface, "Esc back", 15, DIM, (960, 38), "topright")

        if not history.results:
            draw_text(surface, "No sessions yet. Go type something!", 22, DIM, (500, 320), "center")
            return

        summary = pygame.Rect(40, 110, 370, 250)
        panel(surface, summary)
        lines = [
            ("Sessions", str(len(history.results))),
            ("Best WPM", f"{history.best_wpm():.0f}"),
            ("Recent average", f"{history.average_wpm():.0f}"),
        ]
        lines += [(MODE_NAMES[mode], f"best {history.best_wpm(mode):.0f}") for mode in MODE_NAMES if history.filtered(mode)]
        for i, (label, value) in enumerate(lines):
            y = summary.y + 22 + i * 32
            draw_text(surface, label, 18, DIM, (summary.x + 22, y))
            draw_text(surface, value, 18, TEXT, (summary.right - 22, y), "topright")

        self.draw_chart(surface, [r.wpm for r in history.results[-30:]])
        self.draw_weak_keys(surface, history.missed_keys)
        self.draw_recent(surface, history.results[-4:])

    def draw_chart(self, surface, values):
        panel(surface, CHART)
        draw_text(surface, "WPM over your last sessions", 16, DIM, (CHART.x + 20, CHART.y + 14))
        area = pygame.Rect(CHART.x + 30, CHART.y + 50, CHART.width - 60, CHART.height - 80)
        top = max(values + [10]) * 1.15
        pygame.draw.line(surface, PANEL_LIGHT, area.bottomleft, area.bottomright, 1)
        draw_text(surface, f"{top:.0f}", 12, DIM, (area.x - 6, area.y), "topright")
        if len(values) == 1:
            values = values * 2
        step = area.width / (len(values) - 1)
        points = [(area.x + i * step, area.bottom - area.height * v / top) for i, v in enumerate(values)]
        pygame.draw.lines(surface, ACCENT, False, points, 3)
        for point in points:
            pygame.draw.circle(surface, ACCENT, point, 4)

    def draw_weak_keys(self, surface, missed):
        draw_text(surface, "Most missed keys", 16, DIM, (40, 384))
        keys = [(key, n) for key, n in missed.most_common() if key.strip()][:8]
        if not keys:
            draw_text(surface, "None yet, nice!", 18, TEXT, (40, 414))
        for i, (key, count) in enumerate(keys):
            rect = pygame.Rect(40 + i * 66, 412, 56, 56)
            panel(surface, rect, PANEL_LIGHT, 8)
            draw_text(surface, key.upper(), 22, TEXT, (rect.centerx, rect.y + 8), "midtop")
            draw_text(surface, str(count), 13, BAD, (rect.centerx, rect.bottom - 18), "midtop")

    def draw_recent(self, surface, results):
        draw_text(surface, "Recent", 16, DIM, (600, 384))
        for i, result in enumerate(reversed(results)):
            y = 414 + i * 30
            draw_text(surface, MODE_NAMES.get(result.mode, result.mode), 16, TEXT, (600, y))
            draw_text(surface, f"{result.wpm:.0f} WPM  {result.accuracy:.0f}%", 16, ACCENT, (960, y), "topright")
