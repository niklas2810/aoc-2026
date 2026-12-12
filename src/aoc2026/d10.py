"""Day 10: Icy Expanse"""

import heapq
from collections import deque
from collections.abc import Callable, Hashable, Iterable
from functools import partial
from itertools import count
from math import prod
from pathlib import Path

DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]

Region = list[list[str]]
Pos = tuple[int, int]
RobotData = dict[Pos, set[Pos]]  # Position of robot and where it can move to.
SyncState = tuple[Pos, ...]


def flood_fill(r: Region, start: Pos) -> set[Pos]:
    """
    Basic flood fill algorithm that adds neighboring points until the robots area is fully mapped.
    Later, we then check which shelter is in its area.
    """
    seen = set()
    todo = {start}

    while todo:
        x, y = todo.pop()
        seen.add((x, y))

        for dx, dy in DIRECTIONS:
            cx, cy = x + dx, y + dy
            if not (0 <= cx < len(r[0]) and 0 <= cy < len(r)):
                continue
            if (cx, cy) in seen:
                continue
            if r[cy][cx] == "#":  # don't move onto crystals
                continue
            todo.add((cx, cy))
    return seen


def explore_region(r: Region) -> tuple[RobotData, set[Pos]]:
    robots: RobotData = {}
    shelters = set()

    for y, line in enumerate(r):
        for x, c in enumerate(line):
            if c == "@":
                robots[(x, y)] = flood_fill(r, (x, y))
            elif c == "S":
                shelters.add((x, y))

    return robots, shelters


class RegionData:
    def __init__(self, r: Region):
        # Feels weird, but we actually never need the input anymore; just the robots, its shelters and allowed positions per robot
        self.robots, self.shelters = explore_region(r)

    def shelter_for(self, positions: set[Pos]) -> Pos:
        shelters = [s for s in self.shelters if s in positions]
        assert len(shelters) == 1, "Can not deal with 0 or more than 1 shelter"
        return shelters[0]


def manhattan(a: Pos, b: Pos) -> int:
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def get_neighbors(pos: Pos, allowed: set[Pos]):
    x, y = pos
    for dx, dy in DIRECTIONS:
        cx, cy = x + dx, y + dy
        if (cx, cy) in allowed:
            yield (cx, cy)


def a_star[S: Hashable](
    start: S,
    goal: S,
    neighbors: Callable[[S], Iterable[S]],
    heuristic: Callable[[S], int],
) -> tuple[int, list[S]] | None:
    """
    Generic A*. It can run on any type as long as it can be uniquely identified (=hashable).
    See wikipedia for pseudocode: https://en.wikipedia.org/wiki/A*_search_algorithm
    I've heavily modified the pseudocode to use a priority queue, see: https://www.geeksforgeeks.org/python/a-search-algorithm-in-python/

    - start:     initial state
    - goal:      goal state
    - neighbors: yields possible next states; cost of 1 is always assumed (works in this case).
    - heuristic: heuristic of remaining cost (always use 0 for Dijkstra, see "Special cases" on Wikipedia)

    Returns (cost, path) or None if no goal is reachable.
    """
    tie = count()  # tie-breaker so states never get compared directly
    open_heap: list[tuple[int, int, int, S]] = [(heuristic(start), next(tie), 0, start)]
    g_score: dict[S, int] = {start: 0}
    came_from: dict[S, S] = {}

    while open_heap:
        _, _, g, current = heapq.heappop(open_heap)

        if g > g_score[current]:
            continue  # stale entry, a cheaper path was found later

        if current == goal:
            path = [current]
            while current in came_from:
                current = came_from[current]
                path.append(current)
            path.reverse()
            return g, path

        for nxt in neighbors(current):
            tentative = g + 1
            if tentative < g_score.get(nxt, tentative + 1):
                g_score[nxt] = tentative
                came_from[nxt] = current
                heapq.heappush(
                    open_heap, (tentative + heuristic(nxt), next(tie), tentative, nxt)
                )

    return None


def broadcast(state: SyncState, allowed: list[set[Pos]], dx: int, dy: int) -> SyncState:
    """
    Simulate "broadcast" moving mode, where each entry (=every entry in state) moves by dx&dy.
    If the move is invalid (=moving against a wall), the current position is taken.
    """
    return tuple(
        (x + dx, y + dy) if (x + dx, y + dy) in allowed[i] else (x, y)
        for i, (x, y) in enumerate(state)
    )


def bfs_distances(start: Pos, allowed: set[Pos]) -> dict[Pos, int]:
    """
    Do a BFS from a start point to a set of all other points.
    It returns the minimum distance between start and the point (BFS ensures minimum).
    """
    dist = {start: 0}
    queue = deque([start])  # double-ended queue is convenient here
    while queue:
        current = queue.popleft()
        for n in get_neighbors(current, allowed):
            if n not in dist:
                dist[n] = dist[current] + 1
                queue.append(n)
    return dist


def solve_region_broadcast(region: RegionData) -> int:
    """
    Since all robots move in sync, we can build a shared expected start
    and end state that we search with a_star on.
    """
    start: list[Pos] = []
    goal: list[Pos] = []
    allowed: list[set[Pos]] = []

    for robot, positions in region.robots.items():
        shelter = region.shelter_for(positions)
        start.append(robot)
        goal.append(shelter)
        allowed.append(positions)

    # Make sure that robots may never collide, since this will lead to an irresolvable state.
    total = sum(len(a) for a in allowed)
    assert total == len(set().union(*allowed)), "Robots share a sub-maze"

    goal_state: SyncState = tuple(goal)
    # For each shelter, pre-compute the min distance to each possible position using BFS.
    # This is a very useful heuristic for A*
    dists = [bfs_distances(g, a) for g, a in zip(goal, allowed, strict=True)]

    def neighbors(state: SyncState):
        # Simulate what would happen if all robots were to move into one direction at the same time.
        for dx, dy in DIRECTIONS:
            nxt = broadcast(state, allowed, dx, dy)
            if nxt != state:  # We can skip if all robots moved into a wall.
                yield nxt

    def heuristic(state: SyncState) -> int:
        # We pre-computed the distances using BFS above.
        # Take the max distance as h, since all robots need to be on the shelter at the same time.
        return max(d[p] for d, p in zip(dists, state, strict=True))

    result = a_star(tuple(start), goal_state, neighbors, heuristic)
    assert result is not None, "No broadcast sequence reaches the goal"
    return result[0]


def solve_region_individual(region: RegionData) -> int:
    move_sum = 0
    for robot, positions in region.robots.items():
        shelter = region.shelter_for(positions)
        result = a_star(
            robot,
            shelter,
            partial(get_neighbors, allowed=positions),
            partial(manhattan, b=shelter),
        )
        assert result is not None, f"No path from {robot} to {shelter}"
        cost, _ = result  # we don't really need the path here.
        move_sum += cost
    return move_sum


def solve_p1(regions: list[RegionData]) -> int:
    return prod(solve_region_individual(region) for region in regions)


def solve_p2(regions: list[RegionData]) -> int:
    return prod(solve_region_broadcast(region) for region in regions)


def run(in_file: Path):
    blocks = in_file.read_text().split("\n\n")
    region_strs = [[list(line) for line in b.split()] for b in blocks if b.strip()]

    regions = [RegionData(r) for r in region_strs]

    p1 = solve_p1(regions)
    print("P1", p1)

    p2 = solve_p2(regions)
    print("P2", p2)
