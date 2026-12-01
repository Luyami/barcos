"""Regras de resgate compartilhadas pela simulação e pelo piloto genético."""

from dataclasses import dataclass
from itertools import pairwise

from .missions import Mission
from .navigation import Cell, astar

Order = tuple[int, ...]
Fitness = tuple[int, int]


@dataclass(frozen=True)
class Voyage:
    path: tuple[Cell, ...]
    stops: tuple[tuple[int, int], ...]  # (chamada, minuto de chegada)
    fitness: Fitness


class Waters:
    def __init__(self, mission: Mission):
        self.mission = mission
        self.ports = {
            int(mark): (x, y)
            for y, row in enumerate(mission.chart)
            for x, mark in enumerate(row)
            if mark.isdigit()
        }
        self.calls = tuple(range(1, len(mission.deadlines) + 1))
        if set(self.ports) != {0, *self.calls}:
            raise ValueError("Carta com portos incompatíveis com os prazos.")
        self.legs = {}
        for a in sorted(self.ports):
            for b in sorted(self.ports):
                if b <= a:
                    continue
                path = astar(mission.chart, self.ports[a], self.ports[b])
                if not path:
                    raise ValueError(f"Não existe passagem entre {a} e {b}.")
                self.legs[a, b] = path
                self.legs[b, a] = path[::-1]

    def deadline(self, call: int) -> int:
        return self.mission.deadlines[call - 1]

    def arrivals(self, order: Order) -> tuple[tuple[int, int], ...]:
        elapsed = 0
        times = []
        for a, b in pairwise((0, *order)):
            elapsed += len(self.legs[a, b]) - 1
            times.append((b, elapsed))
        return tuple(times)

    def fitness(self, order: Order) -> Fitness:
        if not order:
            return (0, 0)
        times = self.arrivals(order)
        saved = sum(t <= self.deadline(call) for call, t in times)
        duration = times[-1][1] + len(self.legs[order[-1], 0]) - 1
        return saved, -duration

    def voyage(self, order: Order) -> Voyage:
        path = [self.ports[0]]
        if order:
            for a, b in pairwise((0, *order, 0)):
                path.extend(self.legs[a, b][1:])
        return Voyage(tuple(path), self.arrivals(order), self.fitness(order))
