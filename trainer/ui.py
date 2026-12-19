import pygame

from .texts import wrap_indices

WIDTH, HEIGHT = 1000, 640

BG = (17, 19, 27)
PANEL = (29, 32, 44)
PANEL_LIGHT = (44, 48, 64)
TEXT = (222, 226, 236)
DIM = (105, 112, 132)
GOOD = (108, 201, 140)
BAD = (236, 96, 96)
BAD_BG = (78, 36, 42)
ACCENT = (250, 189, 78)
BLUE = (96, 156, 240)

KEY_ROWS = ["1234567890-=", "qwertyuiop[]", "asdfghjkl;'", "zxcvbnm,./"]
ROW_OFFSETS = [0, 0.5, 0.75, 1.25]
SHIFTED = dict(zip('!@#$%^&*()_+{}:"<>?', "1234567890-=[];',./"))

_fonts = {}
_glyphs = {}


def font(size, mono=False):
    key = (size, mono)
    if key not in _fonts:
        names = "dejavusansmono,menlo,consolas,couriernew" if mono else "segoeui,helveticaneue,arial,dejavusans"
        _fonts[key] = pygame.font.SysFont(names, size)
    return _fonts[key]


def glyph(char, size, color):
    key = (char, size, color)
    if key not in _glyphs:
        _glyphs[key] = font(size, mono=True).render(char, True, color)
    return _glyphs[key]


def draw_text(surface, text, size, color, pos, anchor="topleft", mono=False):
    image = font(size, mono).render(text, True, color)
    rect = image.get_rect(**{anchor: pos})
    surface.blit(image, rect)
    return rect


def panel(surface, rect, color=PANEL, radius=12):
    pygame.draw.rect(surface, color, rect, border_radius=radius)


def overlay(surface, alpha=190):
    shade = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
    shade.fill((*BG, alpha))
    surface.blit(shade, (0, 0))


def format_time(seconds):
    return f"{int(seconds // 60)}:{int(seconds % 60):02d}"


def stat_chip(surface, label, value, pos, width=150):
    rect = pygame.Rect(pos, (width, 54))
    panel(surface, rect, PANEL, 10)
    draw_text(surface, label.upper(), 13, DIM, (rect.x + 14, rect.y + 8))
    draw_text(surface, value, 22, TEXT, (rect.x + 14, rect.y + 24))


def draw_passage(surface, session, rect, size=26):
    char_w, glyph_h = font(size, mono=True).size("M")
    line_h = int(glyph_h * 1.55)
    lines = wrap_indices(session.target, max(1, rect.width // char_w))
    cursor = len(session.typed)
    cursor_line = next((n for n, (s, e) in enumerate(lines) if s <= cursor < e), len(lines) - 1)
    visible = max(1, rect.height // line_h)
    first = max(0, min(cursor_line - 1, len(lines) - visible))

    for row, (start, end) in enumerate(lines[first:first + visible]):
        y = rect.top + row * line_h
        for i in range(start, end):
            x = rect.left + (i - start) * char_w
            expected = session.target[i]
            if i < cursor:
                correct = session.typed[i] == expected
                color = GOOD if correct else BAD
                if not correct:
                    pygame.draw.rect(surface, BAD_BG, (x, y, char_w, glyph_h), border_radius=3)
            elif i == cursor and not session.finished:
                color = TEXT
                pygame.draw.rect(surface, ACCENT, (x, y + glyph_h + 2, char_w, 3))
            else:
                color = DIM
            if expected != " ":
                surface.blit(glyph(expected, size, color), (x, y))


def key_for(char):
    if not char:
        return None, False
    if char == " ":
        return " ", False
    if char.isalpha():
        return char.lower(), char.isupper()
    if char in SHIFTED:
        return SHIFTED[char], True
    return char, False


def _draw_key(surface, rect, label, lit, bump=False):
    panel(surface, rect, ACCENT if lit else PANEL_LIGHT, 7)
    color = BG if lit else DIM
    if label:
        draw_text(surface, label, 17, color, rect.center, "center")
    if bump:
        pygame.draw.line(surface, color, (rect.centerx - 6, rect.bottom - 8), (rect.centerx + 6, rect.bottom - 8), 2)


def draw_keyboard(surface, center_x, top, next_char, key=42, gap=6):
    target, shift = key_for(next_char)
    step = key + gap
    left = center_x - 6.5 * step

    for row, (keys, offset) in enumerate(zip(KEY_ROWS, ROW_OFFSETS)):
        y = top + row * step
        for col, label in enumerate(keys):
            rect = pygame.Rect(left + (offset + col) * step, y, key, key)
            _draw_key(surface, rect, label.upper(), label == target, label in "fj")

    shift_y = top + 3 * step
    left_shift = pygame.Rect(left, shift_y, 1.25 * step - gap, key)
    right_shift = pygame.Rect(left + 11.25 * step, shift_y, 1.75 * step - gap, key)
    _draw_key(surface, left_shift, "shift", shift)
    _draw_key(surface, right_shift, "shift", shift)

    space = pygame.Rect(left + 3 * step, top + 4 * step, 6 * step - gap, key)
    _draw_key(surface, space, "", target == " ")
