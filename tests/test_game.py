import unittest
from itertools import permutations

from mare.game import Game
from mare.missions import MISSIONS, Mission
from mare.rescue import Waters


class GameTests(unittest.TestCase):
    def test_deadline_inclusive_and_late_arrival(self):
        w = Waters(Mission("Linha", ("0.1.2",), (2, 3)))
        voyage = w.voyage((1, 2))
        self.assertEqual(voyage.stops, ((1, 2), (2, 4)))
        self.assertEqual(voyage.fitness, (1, -8))
        self.assertEqual(voyage.path[0], voyage.path[-1])
        self.assertEqual(len(voyage.path) - 1, 8)

    def test_passing_an_unscheduled_call_does_not_rescue_it(self):
        w = Waters(Mission("Linha", ("012",), (1, 2)))
        trip = w.voyage((2, 1))
        self.assertEqual(trip.stops, ((2, 2), (1, 3)))
        self.assertEqual(trip.fitness, (1, -4))

    def test_edit_and_incomplete_launch(self):
        g = Game()
        g.select(1)
        g.select(2)
        g.select(1)
        g.select(42)
        self.assertEqual(g.order, [2])
        self.assertFalse(g.launch())
        self.assertEqual(g.phase, "plan")
        self.assertEqual(g.player, g.waters.voyage((2,)))

    def test_pause_speed_and_arrival_clock(self):
        g = Game()
        for call in g.waters.calls:
            g.select(call)
        self.assertTrue(g.launch())
        g.select(1)
        self.assertEqual(len(g.order), 5)
        g.paused = True
        g.tick(10)
        self.assertEqual(g.minutes, 0)
        g.paused = False
        g.speed = 2
        g.tick(1)
        self.assertEqual(g.minutes, 6)
        self.assertEqual(g.saved(g.player), 0)
        g.tick(1)
        self.assertEqual(g.saved(g.player), 1)

    def test_early_launch_uses_same_opponent(self):
        early, late = Game(), Game()
        late.tick(30)
        for g in (early, late):
            for call in g.waters.calls:
                g.select(call)
            g.launch()
        self.assertEqual(early.rival, late.rival)
        self.assertEqual(early.pilot.history, late.pilot.history)

    def test_all_sectors_winnable_and_score_matches_simulation(self):
        for i, mission in enumerate(MISSIONS):
            with self.subTest(sector=mission.name):
                g = Game(i)
                # O oráculo exato só é usado aqui. O adversário usa a evolução.
                optimum = max(permutations(g.waters.calls), key=g.waters.fitness)
                for call in optimum:
                    g.select(call)
                g.launch()
                g.tick(1000)
                self.assertTrue(g.won)
                self.assertEqual(g.saved(g.player), 5)
                self.assertEqual(g.player.fitness, (g.saved(g.player), 1 - len(g.player.path)))
                self.assertEqual(g.rival.fitness, (g.saved(g.rival), 1 - len(g.rival.path)))

    def test_loss_and_tie(self):
        for tie in (True, False):
            g = Game()
            g.tick(30)
            order = g.pilot.best if tie else min(permutations(g.waters.calls), key=g.waters.fitness)
            for call in order:
                g.select(call)
            g.launch()
            g.tick(1000)
            self.assertEqual(g.phase, "result")
            self.assertEqual(g.won, tie)
