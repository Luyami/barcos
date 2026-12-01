"""Interface Pygame. Todas as coordenadas de entrada usam a mesma escala da tela."""

import os
from functools import lru_cache

import pygame as pg

from . import chart
from .game import Game

SIZE = (1120, 752)
PAPER = "#f3f0e6"
CARD = "#fcfaf1"
INK = "#173d44"
MUTED = "#526c6d"
LINE = "#c9cdbf"
RUST = "#a9412e"
RED = "#ba513b"
PALE = "#f3dfcc"
MINT = "#deebdf"


@lru_cache(maxsize=64)
def font(size, bold=False, mono=False):
    family = "Consolas,DejaVu Sans Mono,monospace" if mono else "Segoe UI,DejaVu Sans,Arial"
    return pg.font.SysFont(family, size, bold=bold)


def text(s, value, x, y, size=18, color=INK, bold=False, mono=False, align="left"):
    image = font(size, bold, mono).render(str(value), True, color)
    rect = image.get_rect()
    setattr(rect, align, x)
    rect.centery = y
    s.blit(image, rect)


def panel(s, rect, fill=CARD):
    pg.draw.rect(s, fill, rect, border_radius=10)
    pg.draw.rect(s, LINE, rect, 1, border_radius=10)


def label(s, value, x, y, color=MUTED):
    text(s, value, x, y, 14, color, True, True)


def button(s, rect, value, enabled=True, secondary=False):
    fill = (MINT if secondary else INK) if enabled else "#e1e2d8"
    pg.draw.rect(s, fill, rect, border_radius=6)
    text(
        s,
        value,
        rect.centerx,
        rect.centery,
        17,
        (INK if secondary else CARD) if enabled else MUTED,
        True,
        align="centerx",
    )


class Console:
    ACTION = pg.Rect(782, 438, 290, 43)
    AGAIN = pg.Rect(782, 383, 290, 39)
    UNDO = pg.Rect(1000, 112, 74, 28)
    TRACE = pg.Rect(782, 637, 290, 31)

    def __init__(self, sector=0):
        self.game = Game(sector)
        self.terrain = chart.terrain(self.game)
        self.show_genes = False
        self.show_paths = True
        self.hover = None

    def header(self, s):
        s.fill(PAPER)
        pg.draw.rect(s, INK, (0, 0, 1120, 79))
        # Emblema de sinalização náutica com duas velas sobre uma onda.
        pg.draw.polygon(s, "#f09a64", [(34, 46), (52, 15), (52, 46)])
        pg.draw.polygon(s, "#f5ddaf", [(56, 25), (68, 46), (56, 46)])
        pg.draw.lines(s, "#b6ddcd", False, [(31, 52), (43, 56), (54, 52), (65, 56), (72, 53)], 3)
        text(s, "Maré de Resgate", 88, 32, 34, CARD, True)
        text(s, "CENTRAL DE SALVAMENTO MARÍTIMO", 90, 60, 13, "#b5d2c7", mono=True)
        text(s, "OPERAÇÃO", 850, 39, 14, "#b5d2c7", True, True)
        for i in range(3):
            px = 943 + i * 48
            active = i == self.game.sector
            pg.draw.rect(s, "#eedfbc" if active else "#30555b", (px, 23, 38, 32), border_radius=5)
            text(
                s,
                f"{i + 1:02}",
                px + 19,
                39,
                17,
                INK if active else "#b5d2c7",
                True,
                True,
                "centerx",
            )

    def map(self, s):
        g = self.game
        panel(s, (28, 98, 715, 586))
        label(s, f"CARTA NÁUTICA   /   {g.sector + 1:02}", 49, 120)
        text(s, g.waters.mission.name, 48, 146, 29, INK, True)
        phase_name = {"plan": "Planejamento", "sail": "Em navegação", "result": "Concluída"}[
            g.phase
        ]
        pg.draw.circle(s, RED if g.phase == "sail" else "#4f8775", (574, 140), 4)
        text(s, phase_name, 586, 139, 16, MUTED)
        for i in range(chart.COLS):
            text(
                s,
                chr(65 + i),
                chart.X + i * chart.TILE + 17,
                174,
                11,
                MUTED,
                mono=True,
                align="centerx",
            )
        for j in range(chart.ROWS):
            text(
                s,
                str(j + 1),
                42,
                chart.Y + j * chart.TILE + 17,
                11,
                MUTED,
                mono=True,
                align="centerx",
            )
        s.blit(self.terrain, chart.AREA)
        if self.show_paths:
            chart.draw_path(s, g.player.path, chart.WAKE, -3)
            if self.show_genes or g.phase != "plan":
                chart.draw_path(s, g.rival.path, chart.GHOST, 3, True)
        x, y = chart.center(g.waters.ports[0])
        pg.draw.rect(s, chart.CREAM, (x - 11, y - 11, 22, 22), border_radius=3)
        text(s, "P", x, y, 17, INK, True, True, "centerx")
        arrivals = dict(g.player.stops)
        for call in g.waters.calls:
            x, y = chart.center(g.waters.ports[call])
            visited = call in arrivals and g.phase != "plan" and g.minutes >= arrivals[call]
            fill = chart.CREAM
            if visited:
                fill = chart.GHOST if arrivals[call] <= g.waters.deadline(call) else "#ed9c8e"
            elif call in g.order:
                fill = chart.WAKE
            if self.hover == call and g.phase == "plan":
                pg.draw.circle(s, chart.CREAM, (x, y), 18, 2)
            pg.draw.circle(s, INK, (x, y), 14)
            pg.draw.circle(s, fill, (x, y), 12)
            text(s, call, x, y, 16, INK, True, True, "centerx")
        if g.phase != "plan":
            chart.boat(s, g.rival, g.minutes, chart.GHOST, 5)
            chart.boat(s, g.player, g.minutes, chart.WAKE, -5)
        pg.draw.line(s, chart.WAKE, (52, 660), (78, 660), 4)
        text(s, "Sua rota", 87, 659, 15)
        for x in range(193, 218, 7):
            pg.draw.circle(s, "#467d70", (x, 660), 2)
        text(s, "Piloto genético", 226, 659, 15)
        text(s, "P  Porto", 392, 660, 15, MUTED, mono=True)
        text(s, "1 célula = 1 min", 717, 660, 14, MUTED, mono=True, align="right")

    def plan(self, s):
        g = self.game
        label(s, "SALA DE COMANDO", 782, 126)
        if g.order:
            text(s, "Desfazer", 1072, 126, 14, RUST, True, align="right")
        text(s, "Plano de resgate", 781, 158, 27, INK, True)
        text(s, "Escolha a ordem das cinco chamadas.", 782, 191, 16, MUTED)
        label(s, "CHAMADA", 782, 224)
        label(s, "CHEGADA / PRAZO", 936, 224)
        times = dict(g.player.stops)
        for idx, call in enumerate(g.waters.calls):
            y = 251 + idx * 32
            selected = call in times
            if selected or self.hover == call:
                pg.draw.rect(
                    s, "#f5e8d8" if selected else "#edece3", (780, y - 14, 293, 28), border_radius=4
                )
            pg.draw.circle(s, INK if selected else "#dee2d6", (795, y), 10)
            text(s, call, 795, y, 14, CARD if selected else INK, True, True, "centerx")
            text(s, f"Equipe {call:02}", 815, y, 16)
            arrival = times.get(call)
            due = g.waters.deadline(call)
            text(
                s,
                f"{arrival if selected else '—':>2} / {due:02} min",
                1067,
                y,
                16,
                RUST if selected and arrival > due else MUTED,
                mono=True,
                align="right",
            )
        route = " › ".join(map(str, g.order))
        text(s, "Rota   P" + (f" › {route} › P" if route else ""), 783, 414, 16, INK, True)
        if g.order:
            text(s, f"{-g.player.fitness[1]} min", 1070, 414, 15, MUTED, mono=True, align="right")
        button(s, self.ACTION, f"Iniciar missão   {len(g.order)}/5", len(g.order) == 5)

    def race(self, s):
        g = self.game
        done = g.phase == "result"
        label(s, "RELATÓRIO DE MISSÃO" if done else "TELEMETRIA", 782, 126)
        title = (
            ("Missão cumprida!" if g.won else "Tente outra rota")
            if done
            else ("Em pausa" if g.paused else "Em navegação")
        )
        if g.won and g.sector == 2:
            title = "Campanha concluída!"
        text(s, title, 781, 160, 27, INK, True)
        if done:
            status = (
                "Desempenho igual ao do piloto."
                if g.player.fitness == g.rival.fitness
                else ("Você superou o piloto." if g.won else "O piloto obteve o melhor resultado.")
            )
        else:
            status = f"Relógio da missão    {int(g.minutes):02} min"
        text(s, status, 782, 197, 16, MUTED)
        label(s, "FROTA", 782, 242)
        label(s, "SALVAS", 922, 242)
        label(s, "TEMPO", 1017, 242)
        for i, (name, voyage) in enumerate((("Você", g.player), ("Piloto", g.rival))):
            y = 282 + i * 48
            pg.draw.rect(s, PALE if i == 0 else MINT, (782, y - 18, 290, 37), border_radius=5)
            text(s, name, 795, y, 18, INK, True)
            text(s, f"{g.saved(voyage)}/5", 925, y, 17, INK, mono=True)
            text(
                s,
                f"{min(int(g.minutes), -voyage.fitness[1])} min",
                1061,
                y,
                16,
                MUTED,
                mono=True,
                align="right",
            )
        if done:
            if g.won and g.sector < 2:
                button(s, self.AGAIN, "Refazer operação", secondary=True)
                button(s, self.ACTION, "Próxima operação")
            else:
                button(s, self.ACTION, "Jogar novamente" if g.won else "Replanejar missão")
        else:
            button(s, self.AGAIN, f"Velocidade   {g.speed}×", secondary=True)
            button(s, self.ACTION, "Continuar" if g.paused else "Pausar")

    def genetics(self, s):
        g = self.game
        panel(s, (762, 506, 330, 178), "#e3ebe0")
        label(s, "PILOTO GENÉTICO", 782, 530)
        text(
            s,
            f"GER {g.pilot.generation:02}/{g.pilot.LIMIT}",
            1072,
            530,
            14,
            MUTED,
            True,
            True,
            "right",
        )
        score, elapsed = g.pilot.history[-1]
        text(s, f"{score}/5 resgates", 782, 560, 23, INK, True)
        text(s, f"{-elapsed} min", 1072, 561, 18, INK, mono=True, align="right")
        text(s, "Resgates por geração", 782, 597, 14, MUTED)
        graph = pg.Rect(945, 586, 126, 27)
        pg.draw.rect(s, "#cddccd", graph, border_radius=3)
        points = [
            (
                graph.x + 3 + round(i * (graph.w - 6) / g.pilot.LIMIT),
                graph.bottom - 3 - round(sc * (graph.h - 6) / 5),
            )
            for i, (sc, _) in enumerate(g.pilot.history)
        ]
        if len(points) > 1:
            pg.draw.lines(s, "#387666", False, points, 2)
        pg.draw.circle(s, INK, points[-1], 3)
        pg.draw.line(s, LINE, (782, 627), (1072, 627))
        if g.phase == "plan":
            text(
                s,
                ("Ocultar" if self.show_genes else "Ver") + " rota do piloto  [G]",
                782,
                652,
                16,
                INK,
                True,
            )
        else:
            text(s, "População de 18 rotas", 782, 652, 16, MUTED)

    def render(self, s):
        self.header(s)
        self.map(s)
        panel(s, (762, 98, 330, 397))
        if self.game.phase == "plan":
            self.plan(s)
        else:
            self.race(s)
        self.genetics(s)
        pg.draw.line(s, LINE, (28, 703), (1092, 703))
        text(
            s,
            "Iguale ou supere o piloto em resgates. No empate, vence o menor tempo de volta.",
            28,
            726,
            17,
            INK,
        )
        text(s, "A  Rotas   ·   Esc  Sair", 1092, 726, 15, MUTED, mono=True, align="right")

    def pick(self, pos):
        if pos is None:
            return None
        for i, call in enumerate(self.game.waters.calls):
            if pg.Rect(780, 237 + i * 32, 293, 28).collidepoint(pos):
                return call
        return chart.marker_at(self.game, pos)

    def action(self):
        g = self.game
        if g.phase == "plan":
            g.launch()
        elif g.phase == "sail":
            g.paused = not g.paused
        else:
            self.__init__((g.sector + 1) % 3 if g.won else g.sector)

    def secondary(self):
        g = self.game
        if g.phase == "sail":
            g.speed = {1: 2, 2: 4, 4: 1}[g.speed]
        elif g.phase == "result" and g.won and g.sector < 2:
            self.__init__(g.sector)

    def click(self, pos):
        if pos is None:
            return
        g = self.game
        call = self.pick(pos)
        if g.phase == "plan" and call:
            g.select(call)
        elif self.ACTION.collidepoint(pos):
            self.action()
        elif self.AGAIN.collidepoint(pos) and g.phase != "plan":
            self.secondary()
        elif self.TRACE.collidepoint(pos) and g.phase == "plan":
            self.show_genes = not self.show_genes
        elif self.UNDO.collidepoint(pos) and g.phase == "plan" and g.order:
            g.select(g.order[-1])

    def key(self, key):
        g = self.game
        if pg.K_1 <= key <= pg.K_5:
            g.select(key - pg.K_0)
        elif key == pg.K_BACKSPACE and g.order:
            g.select(g.order[-1])
        elif key in (pg.K_RETURN, pg.K_SPACE):
            self.action()
        elif key == pg.K_g and g.phase == "plan":
            self.show_genes = not self.show_genes
        elif key == pg.K_a:
            self.show_paths = not self.show_paths
        elif key == pg.K_v and g.phase == "sail":
            self.secondary()


def viewport(size):
    factor = min(size[0] / SIZE[0], size[1] / SIZE[1])
    rect = pg.Rect(0, 0, max(1, round(SIZE[0] * factor)), max(1, round(SIZE[1] * factor)))
    rect.center = size[0] // 2, size[1] // 2
    return rect


def logical_pos(point, rect):
    if rect.collidepoint(point):
        return ((point[0] - rect.x) * SIZE[0] / rect.w, (point[1] - rect.y) * SIZE[1] / rect.h)
    return None


def main():
    os.environ.setdefault("SDL_VIDEO_CENTERED", "1")
    pg.display.init()
    pg.font.init()
    try:
        desktop = pg.display.get_desktop_sizes()[0]
        scale = min(1, desktop[0] * 0.95 / SIZE[0], desktop[1] * 0.88 / SIZE[1])
        screen = pg.display.set_mode(tuple(round(v * scale) for v in SIZE), pg.RESIZABLE)
        pg.display.set_caption("Maré de Resgate")
        canvas = pg.Surface(SIZE)
        console = Console()
        clock = pg.time.Clock()
        while True:
            elapsed = min(0.15, clock.tick(60) / 1000)
            rect = viewport(screen.get_size())
            for event in pg.event.get():
                if event.type == pg.QUIT or (event.type == pg.KEYDOWN and event.key == pg.K_ESCAPE):
                    return
                if event.type == pg.KEYDOWN:
                    console.key(event.key)
                elif event.type == pg.MOUSEBUTTONDOWN and event.button == 1:
                    console.click(logical_pos(event.pos, rect))
            console.hover = console.pick(logical_pos(pg.mouse.get_pos(), rect))
            console.game.tick(elapsed)
            console.render(canvas)
            screen.fill(INK)
            frame = canvas if rect.size == SIZE else pg.transform.smoothscale(canvas, rect.size)
            screen.blit(frame, rect)
            pg.display.flip()
    finally:
        font.cache_clear()
        pg.quit()
