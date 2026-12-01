"""Busca A* em uma carta náutica com movimentos ortogonais de custo unitário."""

from heapq import heappop, heappush

Cell = tuple[int, int]
Chart = tuple[str, ...]


def navigable(chart: Chart, cell: Cell) -> bool:
    x, y = cell
    return 0 <= y < len(chart) and 0 <= x < len(chart[y]) and chart[y][x] != "#"


def astar(chart: Chart, start: Cell, goal: Cell) -> tuple[Cell, ...]:
    """Devolve um caminho mínimo inclusivo. Uma tupla vazia indica falha."""
    if not navigable(chart, start) or not navigable(chart, goal):
        return ()

    def heuristic(p: Cell) -> int:
        return abs(p[0] - goal[0]) + abs(p[1] - goal[1])

    costs = {start: 0}
    parent: dict[Cell, Cell] = {}
    frontier = [(heuristic(start), 0, start)]
    while frontier:
        _, distance, cell = heappop(frontier)
        if distance != costs[cell]:
            continue
        if cell == goal:
            path = [cell]
            while path[-1] != start:
                path.append(parent[path[-1]])
            return tuple(reversed(path))
        x, y = cell
        for candidate in ((x + 1, y), (x, y + 1), (x - 1, y), (x, y - 1)):
            if not navigable(chart, candidate):
                continue
            next_cost = distance + 1
            if next_cost < costs.get(candidate, float("inf")):
                costs[candidate] = next_cost
                parent[candidate] = cell
                heappush(frontier, (next_cost + heuristic(candidate), next_cost, candidate))
    return ()
