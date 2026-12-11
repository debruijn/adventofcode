from collections.abc import Iterator
from functools import lru_cache
from heapq import heappop, heappush
from typing import Union

from util.util import ProcessInput, run_day


# These indexes match the order of the directional-neighbour tuple below.
up, down, left, right = range(4)


def get_neighbour_states(
    positions: tuple[int, ...],
    neighbours: dict[int, tuple[int, ...]],
) -> Iterator[tuple[int, ...]]:
    # Part 1 moves one robot per step. The sorted tuple represents indistinguishable robots,
    # so the same arrangement always has the same state key.
    occupied_positions = set(positions)
    for i, position in enumerate(positions):
        for new_position in neighbours[position]:
            if new_position in occupied_positions:
                continue
            new_positions = list(positions)
            new_positions[i] = new_position
            new_positions.sort()
            yield tuple(new_positions)


def solve_component(
    robots: list[int],
    shelters: list[int],
    neighbours: dict[int, tuple[int, ...]],
) -> int | None:
    # Measure each cell's shortest walking distance to every shelter in this region.
    distances_to_shelters: list[dict[int, int]] = []
    for shelter in shelters:
        distances = {shelter: 0}
        cells_to_check = [shelter]
        for position in cells_to_check:
            for neighbour in neighbours[position]:
                if neighbour not in distances:
                    distances[neighbour] = distances[position] + 1
                    cells_to_check.append(neighbour)
        distances_to_shelters.append(distances)

    @lru_cache(maxsize=100_000)
    def get_distance_lower_bound(robot_positions: tuple[int, ...]) -> int:
        # Each robot chooses its nearest shelter independently; shared shelter choices make
        # this cheaper estimate weaker than a one-to-one assignment, but still a lower bound.
        nearest_distances: list[int] = []
        for robot_position in robot_positions:
            nearest_distance = min(
                distance_by_shelter.get(robot_position, 10**9)
                for distance_by_shelter in distances_to_shelters
            )
            nearest_distances.append(nearest_distance)
        return sum(nearest_distances)

    start: tuple[int, ...] = tuple(sorted(robots))
    initial_lower_bound = get_distance_lower_bound(start)
    if initial_lower_bound >= 10**9:
        return None

    # A* explores the state with the smallest known steps plus estimated remaining steps.
    frontier = [(initial_lower_bound, 0, start)]
    best_distances = {start: 0}
    shelter_positions = set(shelters)

    while frontier:
        _, steps, positions = heappop(frontier)
        if best_distances[positions] != steps:
            continue
        if all(position in shelter_positions for position in positions):
            return steps

        for new_positions in get_neighbour_states(positions, neighbours):
            new_steps = steps + 1
            # A state already reached in fewer steps cannot improve the answer.
            if new_steps >= best_distances.get(new_positions, float('inf')):
                continue
            lower_bound = get_distance_lower_bound(new_positions)
            if lower_bound >= 10**9:
                continue
            best_distances[new_positions] = new_steps
            heappush(frontier, (new_steps + lower_bound, new_steps, new_positions))

    return None


def solve_puzzle(puzzle) -> int:
    n, m = len(puzzle), len(puzzle[0])
    robots, paths, shelters = [], set(), set()

    # Store cells as one integer so grid neighbours are quick to calculate.
    for i, row in enumerate(puzzle):
        for j, el in enumerate(row):
            position = i * m + j
            if el == '@':
                robots.append(position)
                paths.add(position)
            elif el == '.':
                paths.add(position)
            elif el == 'S':
                shelters.add(position)
                paths.add(position)

    neighbours: dict[int, tuple[int, ...]] = {}
    # Only add orthogonal neighbours that are walkable; edges and walls have no neighbour.
    for position in paths:
        i, j = divmod(position, m)
        possible_neighbours = []
        if i > 0 and position - m in paths:
            possible_neighbours.append(position - m)
        if i < n - 1 and position + m in paths:
            possible_neighbours.append(position + m)
        if j > 0 and position - 1 in paths:
            possible_neighbours.append(position - 1)
        if j < m - 1 and position + 1 in paths:
            possible_neighbours.append(position + 1)
        neighbours[position] = tuple(possible_neighbours)

    # In Part 1, disconnected regions never affect one another, so solve and add them separately.
    components = []
    unvisited_paths = set(paths)
    while unvisited_paths:
        # Flood-fill one connected region at a time.
        component = {unvisited_paths.pop()}
        cells_to_check = list(component)
        for position in cells_to_check:
            for neighbour in neighbours[position]:
                if neighbour in unvisited_paths:
                    unvisited_paths.remove(neighbour)
                    component.add(neighbour)
                    cells_to_check.append(neighbour)

        component_robots = [position for position in robots if position in component]
        if not component_robots:
            continue
        component_shelters = [position for position in shelters if position in component]
        components.append((component_robots, component_shelters))

    # Part 1 moves just one robot per turn, so independent regions' minimum steps add.
    steps = 0
    for component_robots, component_shelters in components:
        component_steps = solve_component(
            component_robots,
            component_shelters,
            neighbours,
        )
        if component_steps is None:
            return 0
        steps += component_steps

    return steps


def move_robots_together(
    positions: tuple[int, ...],
    neighbours_by_direction: dict[int, tuple[int | None, ...]],
    direction: int,
) -> tuple[int, ...]:
    occupied_positions = set(positions)
    moving_positions = set()
    new_positions = []

    # Process leading robots first. Followers may enter a cell vacated this turn, but not one
    # occupied by a robot that is blocked and stays put.
    for position in sorted(positions, reverse=direction in (down, right)):
        new_position = neighbours_by_direction[position][direction]
        if (
            new_position is None
            or (
                new_position in occupied_positions
                and new_position not in moving_positions
            )
        ):
            new_positions.append(position)
        else:
            new_positions.append(new_position)
            moving_positions.add(position)

    # Re-sort because robot identity does not matter to later searches.
    return tuple(sorted(new_positions))


def solve_puzzle_together(puzzle) -> int:
    n, m = len(puzzle), len(puzzle[0])
    robots, paths, shelters = [], set(), set()

    # Keep every robot's starting cell walkable, just like floor and shelter cells.
    for i, row in enumerate(puzzle):
        for j, el in enumerate(row):
            position = i * m + j
            if el == '@':
                robots.append(position)
                paths.add(position)
            elif el == '.':
                paths.add(position)
            elif el == 'S':
                shelters.add(position)
                paths.add(position)

    neighbours_by_direction: dict[int, tuple[int | None, ...]] = {}
    for position in paths:
        i, j = divmod(position, m)
        # None means this robot hits a wall or edge and stays in place for that command.
        neighbours_by_direction[position] = (
            position - m if i > 0 and position - m in paths else None,
            position + m if i < n - 1 and position + m in paths else None,
            position - 1 if j > 0 and position - 1 in paths else None,
            position + 1 if j < m - 1 and position + 1 in paths else None,
        )

    if not robots:
        return 0

    start: tuple[int, ...] = tuple(sorted(robots))
    shelter_positions = set(shelters)
    if all(position in shelter_positions for position in start):
        return 0

    # Reverse the one-robot move graph so distances can be found by searching outward from
    # shelters instead of running a separate search from every possible cell.
    reverse_neighbours = {position: [] for position in paths}
    for position, possible_neighbours in neighbours_by_direction.items():
        for neighbour in possible_neighbours:
            target = position if neighbour is None else neighbour
            reverse_neighbours[target].append(position)

    distances_to_shelters = {position: 0 for position in shelters}
    cells_to_check = list(shelters)
    for position in cells_to_check:
        for previous_position in reverse_neighbours[position]:
            if previous_position not in distances_to_shelters:
                distances_to_shelters[previous_position] = (
                    distances_to_shelters[position] + 1
                )
                cells_to_check.append(previous_position)

    def get_distance_lower_bound(robot_positions: tuple[int, ...]) -> int:
        distances = [
            distances_to_shelters.get(robot_position, 10**9)
            for robot_position in robot_positions
        ]
        # The farthest robot needs at least this many shared commands to reach a shelter.
        return max(distances)

    initial_lower_bound = get_distance_lower_bound(start)
    if initial_lower_bound >= 10**9:
        return 0

    # A* still searches the joint robot arrangement, but has at most four next states:
    # one for each shared direction command.
    frontier: list[tuple[int, int, tuple[int, ...]]] = [
        (initial_lower_bound, 0, start)
    ]
    best_distances = {start: 0}
    while frontier:
        _, negative_steps, positions = heappop(frontier)
        steps = -negative_steps
        if best_distances[positions] != steps:
            continue
        if all(position in shelter_positions for position in positions):
            return steps

        for direction in (up, down, left, right):
            new_positions = move_robots_together(
                positions,
                neighbours_by_direction,
                direction,
            )
            new_steps = steps + 1
            # Keep only the shortest known route to each joint arrangement.
            if new_steps >= best_distances.get(new_positions, 10**18):
                continue
            lower_bound = get_distance_lower_bound(new_positions)
            if lower_bound >= 10**9:
                continue
            best_distances[new_positions] = new_steps
            heappush(
                frontier,
                (new_steps + lower_bound, -new_steps, new_positions),
            )

    return 0


def run_all(example_run: Union[int, bool]):
    data = ProcessInput(example_run=example_run, day=10, year=2026).data
    # Every non-empty block is a puzzle; important lesson learnt: the real input has a different count than the example.
    puzzles = []
    puzzle = []
    for row in data:
        if row:  # row is not empty string
            puzzle.append(row)
        elif puzzle:  # puzzle is not empty list
            puzzles.append(puzzle)
            puzzle = []
    if puzzle:
        puzzles.append(puzzle)

    # Puzzle blocks are independent, so each part's overall answer is their product.
    results = [solve_puzzle(puzzle) for puzzle in puzzles]
    result_part1 = 1
    for result in results:
        result_part1 *= result
    results_part2 = [solve_puzzle_together(puzzle) for puzzle in puzzles]
    result_part2 = 1
    for result in results_part2:
        result_part2 *= result

    extra_out = {
        'Number of puzzles': len(puzzles),
        'Number of rows in input': len(data),
    }
    return result_part1, result_part2, extra_out


if __name__ == '__main__':
    run_day(run_all, [1])
