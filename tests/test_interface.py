import os
import unittest
from unittest.mock import patch

os.environ["SDL_VIDEODRIVER"] = "dummy"
os.environ["SDL_AUDIODRIVER"] = "dummy"
os.environ["PYGAME_HIDE_SUPPORT_PROMPT"] = "1"

import pygame as pg
from mare.chart import center
from mare.interface import SIZE, Console, font, logical_pos, main, viewport


class InterfaceTests(unittest.TestCase):
    def setUp(self):
        pg.init()
        self.addCleanup(pg.quit)
        self.addCleanup(font.cache_clear)

    def test_mouse_keyboard_and_rendered_phases(self):
        c = Console()
        s = pg.Surface(SIZE)
        c.click(center(c.game.waters.ports[1]))
        c.click((950, 283))  # Equipe 02 na lista
        c.key(pg.K_BACKSPACE)
        self.assertEqual(c.game.order, [1])
        c.key(pg.K_g)
        self.assertTrue(c.show_genes)
        c.key(pg.K_a)
        self.assertFalse(c.show_paths)
        c.render(s)
        for key in (pg.K_2, pg.K_3, pg.K_4, pg.K_5):
            c.key(key)
        c.click(c.ACTION.center)
        self.assertEqual(c.game.phase, "sail")
        c.click(c.AGAIN.center)
        self.assertEqual(c.game.speed, 2)
        c.key(pg.K_SPACE)
        self.assertTrue(c.game.paused)
        c.render(s)
        c.key(pg.K_SPACE)
        c.game.tick(500)
        c.render(s)
        self.assertEqual(c.game.phase, "result")
        self.assertFalse(c.game.won)
        c.click(c.ACTION.center)
        self.assertEqual(c.game.order, [])
        self.assertEqual(c.game.sector, 0)

    def test_campaign_progression(self):
        c = Console()
        for sector in range(3):
            self.assertEqual(c.game.sector, sector)
            c.game.tick(30)
            for call in c.game.pilot.best:
                c.key(pg.K_0 + call)
            c.key(pg.K_RETURN)
            c.game.tick(100)
            self.assertTrue(c.game.won)
            c.render(pg.Surface(SIZE))
            c.key(pg.K_RETURN)
        self.assertEqual((c.game.sector, c.game.phase), (0, "plan"))

    def test_letterbox_coordinates(self):
        rect = viewport((560, 500))
        self.assertEqual(rect.size, (560, 376))
        self.assertIsNone(logical_pos((0, 0), rect))
        self.assertEqual(logical_pos(rect.center, rect), (560, 376))

    def test_normal_entry_point_renders_and_quits(self):
        events = [[], [pg.event.Event(pg.QUIT)]]
        with (
            patch("pygame.event.get", side_effect=events),
            patch("pygame.display.flip", wraps=pg.display.flip) as flip,
        ):
            main()
            flip.assert_called_once()
        self.assertFalse(pg.display.get_init())
