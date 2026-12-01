"""Ilustração procedural e camadas de navegação da carta marítima."""

import itertools
import math
from random import Random

import pygame as pg

from .game import Game

TILE = 35
X, Y = 53, 183
COLS, ROWS = 19, 13
AREA = pg.Rect(X, Y, COLS * TILE, ROWS * TILE)
SEA = (24, 63, 74)
WAKE = (255, 163, 96)
GHOST = (136, 231, 202)
CREAM = (250, 243, 217)


def center(cell):
    x, y = cell
    return X + round((x + 0.5) * TILE), Y + round((y + 0.5) * TILE)


def terrain(game: Game) -> pg.Surface:
    """As camadas costeiras usam exclusivamente as células bloqueadas pelo A*."""
    surface = pg.Surface(AREA.size)
    surface.fill(SEA)
    rng = Random(10 + game.sector)
    chart = game.waters.mission.chart
    land = {(x, y) for y, row in enumerate(chart) for x, mark in enumerate(row) if mark == "#"}
    for y in range(ROWS):
        for x in range(COLS):
            a, b = x * TILE, y * TILE
            pg.draw.rect(surface, (31, 71, 81), (a, b, TILE + 1, TILE + 1), 1)
            if (x, y) not in land and rng.random() < 0.39:
                s, t = a + rng.randint(6, 20), b + rng.randint(8, 25)
                pg.draw.lines(
                    surface,
                    (48, 87, 94),
                    False,
                    [(s - 4, t + 1), (s, t), (s + 4, t + 1), (s + 8, t)],
                )
    for inset, cut, color in [
        (-3, 11, (59, 104, 106)),
        (0, 11, (207, 198, 152)),
        (3, 10, (133, 156, 121)),
        (6, 8, (102, 138, 112)),
    ]:
        for x, y in sorted(land):
            l, t, r, b = x * TILE, y * TILE, (x + 1) * TILE, (y + 1) * TILE
            west, east = (x - 1, y) not in land, (x + 1, y) not in land
            north, south = (x, y - 1) not in land, (x, y + 1) not in land
            l, r, t, b = l + inset * west, r - inset * east, t + inset * north, b - inset * south
            nw, ne, se, sw = (
                cut * (west and north),
                cut * (east and north),
                cut * (east and south),
                cut * (west and south),
            )
            pg.draw.polygon(
                surface,
                color,
                [
                    (l + nw, t),
                    (r - ne, t),
                    (r, t + ne),
                    (r, b - se),
                    (r - se, b),
                    (l + sw, b),
                    (l, b - sw),
                    (l, t + nw),
                ],
            )
    for x, y in sorted(land):
        for _ in range(rng.randrange(1, 4)):
            a, b = x * TILE + rng.randint(10, 25), y * TILE + rng.randint(10, 25)
            h = rng.randint(4, 9)
            pg.draw.line(surface, (76, 104, 88), (a, b), (a, b + 3), 2)
            pg.draw.polygon(surface, (64, 102, 86), [(a - h // 2, b), (a, b - h), (a + h // 2, b)])
            pg.draw.line(surface, (156, 174, 134), (a - h // 2, b - 1), (a, b - h))
    return surface


def draw_path(surface, path, color, offset=0, dotted=False):
    points = [(x + offset, y + offset) for x, y in map(center, path)]
    for a, b in itertools.pairwise(points):
        if dotted:
            for f in (0.2, 0.5, 0.8):
                pg.draw.circle(
                    surface,
                    color,
                    (round(a[0] + (b[0] - a[0]) * f), round(a[1] + (b[1] - a[1]) * f)),
                    2,
                )
        else:
            pg.draw.line(surface, (40, 57, 58), a, b, 5)
            pg.draw.line(surface, color, a, b, 3)


def boat(surface, voyage, minutes, color, offset):
    path = voyage.path
    index = min(int(minutes), len(path) - 1)
    a, b = path[index], path[min(index + 1, len(path) - 1)]
    fraction = min(1, minutes - index)
    x, y = center((a[0] + (b[0] - a[0]) * fraction, a[1] + (b[1] - a[1]) * fraction))
    x, y = x + offset, y + offset
    angle = math.atan2(b[1] - a[1], b[0] - a[0]) if a != b else -math.pi / 2

    def point(u, v):
        return round(x + u * math.cos(angle) - v * math.sin(angle)), round(
            y + u * math.sin(angle) + v * math.cos(angle)
        )

    hull = [point(12, 0), point(3, -6), point(-9, -5), point(-9, 5), point(3, 6)]
    pg.draw.polygon(surface, color, hull)
    pg.draw.polygon(surface, (11, 41, 51), hull, 2)
    pg.draw.line(surface, CREAM, point(-4, 0), point(2, 0), 3)


def marker_at(game: Game, point) -> int | None:
    for call in game.waters.calls:
        x, y = center(game.waters.ports[call])
        if math.dist((x, y), point) <= 18:
            return call
    return None
