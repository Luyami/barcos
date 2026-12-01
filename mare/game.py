"""Estados da partida e relógio simulado, independentes da interface gráfica."""

from .evolution import Pilot
from .missions import MISSIONS
from .rescue import Voyage, Waters


class Game:
    def __init__(self, sector: int = 0):
        self.sector = sector
        self.waters = Waters(MISSIONS[sector])
        self.pilot = Pilot(self.waters.calls, self.waters.fitness, (82, 32, 61)[sector])
        self.order: list[int] = []
        self.phase = "plan"
        self.minutes = 0.0
        self.speed = 1
        self.paused = False
        self.evolution_time = 0.0
        self.player = self.waters.voyage(())
        self.rival = self.waters.voyage(self.pilot.best)

    def select(self, call: int) -> None:
        if self.phase != "plan" or call not in self.waters.calls:
            return
        if call in self.order:
            self.order.remove(call)
        else:
            self.order.append(call)
        self.player = self.waters.voyage(tuple(self.order))

    def evolve(self) -> None:
        self.pilot.step()
        self.rival = self.waters.voyage(self.pilot.best)

    def launch(self) -> bool:
        if self.phase != "plan" or len(self.order) != len(self.waters.calls):
            return False
        while self.pilot.generation < self.pilot.LIMIT:
            self.evolve()
        self.phase = "sail"
        return True

    def tick(self, seconds: float) -> None:
        if self.phase == "plan":
            self.evolution_time += seconds
            while self.evolution_time >= 0.22 and self.pilot.generation < self.pilot.LIMIT:
                self.evolve()
                self.evolution_time -= 0.22
        elif self.phase == "sail" and not self.paused:
            end = max(len(self.player.path), len(self.rival.path)) - 1
            self.minutes = min(end, self.minutes + seconds * 3 * self.speed)
            if self.minutes >= end:
                self.phase = "result"

    def saved(self, voyage: Voyage) -> int:
        return sum(
            t <= self.minutes and t <= self.waters.deadline(call) for call, t in voyage.stops
        )

    @property
    def won(self) -> bool:
        return self.phase == "result" and self.player.fitness >= self.rival.fitness
