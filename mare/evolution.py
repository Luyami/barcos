"""Algoritmo genético para permutações de chamadas de socorro."""

from collections.abc import Callable
from random import Random

from .rescue import Fitness, Order


def crossover(first: Order, second: Order, rng: Random) -> Order:
    """Order crossover (OX), com preenchimento circular a partir do corte final."""
    left, right = sorted(rng.sample(range(len(first)), 2))
    child = [0] * len(first)
    child[left : right + 1] = first[left : right + 1]
    remaining = [gene for gene in second[right + 1 :] + second[: right + 1] if gene not in child]
    slots = list(range(right + 1, len(first))) + list(range(left))
    for slot, gene in zip(slots, remaining):
        child[slot] = gene
    return tuple(child)


def mutate(order: Order, rng: Random) -> Order:
    genes = list(order)
    a, b = rng.sample(range(len(genes)), 2)
    genes[a], genes[b] = genes[b], genes[a]
    return tuple(genes)


class Pilot:
    SIZE = 18
    LIMIT = 35
    MUTATION = 0.22

    def __init__(self, calls: Order, evaluate: Callable[[Order], Fitness], seed: int):
        self.rng = Random(seed)
        self.evaluate = evaluate
        self.population = [tuple(self.rng.sample(calls, len(calls))) for _ in range(self.SIZE)]
        self.generation = 0
        self.history: list[Fitness] = []
        self.rank()

    def rank(self) -> None:
        self.population.sort(key=self.evaluate, reverse=True)
        self.history.append(self.evaluate(self.population[0]))

    @property
    def best(self) -> Order:
        return self.population[0]

    def tournament(self) -> Order:
        return max(self.rng.sample(self.population, 3), key=self.evaluate)

    def step(self) -> None:
        if self.generation >= self.LIMIT:
            return
        children = self.population[:2]
        while len(children) < self.SIZE:
            child = crossover(self.tournament(), self.tournament(), self.rng)
            if self.rng.random() < self.MUTATION:
                child = mutate(child, self.rng)
            children.append(child)
        self.population = children
        self.generation += 1
        self.rank()
