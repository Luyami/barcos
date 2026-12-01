import unittest
from collections import deque
from itertools import combinations, pairwise, permutations
from random import Random

from mare.evolution import Pilot, crossover, mutate
from mare.missions import MISSIONS, Mission
from mare.navigation import astar
from mare.rescue import Waters


def bfs_distance(chart, start, goal):
    """Oráculo de teste que percorre o mapa por camadas, sem heurística."""
    queue = deque([(start, 0)])
    visited = {start}
    while queue:
        (x, y), distance = queue.popleft()
        if (x, y) == goal:
            return distance
        for a, b in ((x, y - 1), (x - 1, y), (x, y + 1), (x + 1, y)):
            if (a, b) in visited or not (0 <= b < len(chart) and 0 <= a < len(chart[b])):
                continue
            if chart[b][a] != "#":
                visited.add((a, b))
                queue.append(((a, b), distance + 1))
    return None


class NavigationTests(unittest.TestCase):
    def test_minimum_distance_and_collision_free_steps(self):
        for mission in MISSIONS:
            waters = Waters(mission)
            for a, b in combinations(waters.ports, 2):
                with self.subTest(mission=mission.name, leg=(a, b)):
                    start, goal = waters.ports[a], waters.ports[b]
                    path = waters.legs[a, b]
                    self.assertEqual((path[0], path[-1]), (start, goal))
                    self.assertEqual(len(path) - 1, bfs_distance(mission.chart, start, goal))
                    for (x, y), (u, v) in pairwise(path):
                        self.assertEqual(abs(x - u) + abs(y - v), 1)
                        self.assertIn(mission.chart[v][u], ".012345")
                    self.assertEqual(waters.legs[b, a], path[::-1])

    def test_same_water_cell(self):
        self.assertEqual(astar(("...",), (1, 0), (1, 0)), ((1, 0),))

    def test_unreachable_blocked_or_outside(self):
        for start, goal in [
            ((0, 0), (2, 0)),
            ((1, 0), (2, 0)),
            ((0, 0), (1, 0)),
            ((-1, 0), (0, 0)),
            ((0, 0), (3, 0)),
        ]:
            with self.subTest(start=start, goal=goal):
                self.assertEqual(astar((".#.",), start, goal), ())

    def test_disconnected_mission_rejected(self):
        with self.assertRaises(ValueError):
            Waters(Mission("Teste", ("0#1",), (5,)))


class EvolutionTests(unittest.TestCase):
    def test_operators_preserve_permutations(self):
        rng = Random(109)
        calls = (1, 2, 3, 4, 5)
        for parent in permutations(calls):
            child = crossover(parent, tuple(reversed(parent)), rng)
            self.assertCountEqual(child, calls)
            mutant = mutate(child, rng)
            self.assertCountEqual(mutant, calls)
            self.assertEqual(sum(a != b for a, b in zip(child, mutant)), 2)

    def test_population_elitism_and_generation_limit(self):
        w = Waters(MISSIONS[0])
        p = Pilot(w.calls, w.fitness, 31)
        for _ in range(p.LIMIT + 2):
            p.step()
            self.assertEqual(len(p.population), p.SIZE)
            for order in p.population:
                self.assertCountEqual(order, w.calls)
        self.assertEqual(p.generation, p.LIMIT)
        self.assertEqual(len(p.history), p.LIMIT + 1)
        self.assertEqual(p.history, sorted(p.history))
        self.assertGreater(p.history[-1], p.history[0])

    def test_reproducible_population_and_history(self):
        w = Waters(MISSIONS[1])
        first = Pilot(w.calls, w.fitness, 19)
        second = Pilot(w.calls, w.fitness, 19)
        for _ in range(10):
            first.step()
            second.step()
        self.assertEqual(first.population, second.population)
        self.assertEqual(first.history, second.history)
