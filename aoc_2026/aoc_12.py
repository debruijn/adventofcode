import math
from heapq import heappop, heappush
from typing import Union

from util.util import ProcessInput, run_day


up, right, down, left = range(4)

# Each room summary stores distances between its four center-edge portals,
# and from any open cell on each outer side to those same portals.
Distance = int | float
RoomMetrics = tuple[list[list[Distance]], list[list[Distance]]]


# Read every room's two grids and check their shapes and labels.
def process_rooms(data: list[str]) -> tuple[dict[str, list[str]], dict[str, list[str]]]:
    recursive_grids: dict[str, list[str]] = {}
    mundane_grids: dict[str, list[str]] = {}

    # Split the input into header, recursive-grid, and mundane-grid blocks.
    input_blocks = []
    current_block = []
    for row in data:
        if row:
            current_block.append(row)
        elif current_block:
            input_blocks.append(current_block)
            current_block = []
    if current_block:
        input_blocks.append(current_block)

    for block_index in range(0, len(input_blocks), 3):
        header_block = input_blocks[block_index]
        recursive_grid = input_blocks[block_index + 1]
        mundane_grid = input_blocks[block_index + 2]

        header_parts = header_block[0].split('"')
        room_name = header_parts[1]

        recursive_grids[room_name] = recursive_grid
        mundane_grids[room_name] = mundane_grid

    room_grids = recursive_grids, mundane_grids
    return room_grids


# Find the four portal cells halfway along the room's sides - the puzzle happens to have this property
def get_port_cells(grid_size: int) -> tuple[tuple[int, int], ...]:
    middle = grid_size // 2
    last = grid_size - 1
    port_cells = (
        (0, middle),
        (middle, last),
        (last, middle),
        (middle, 0),
    )
    return port_cells


# Grow the list as we find cells, so it also acts as the flood-fill queue.
def get_grid_distances(grid: list[str], starting_cells: list[tuple[int, int]]) -> dict[tuple[int, int], int]:
    grid_height = len(grid)
    grid_width = len(grid[0])
    open_starting_cells = [
        cell
        for cell in starting_cells
        if grid[cell[0]][cell[1]] == '.'
    ]
    distances = {cell: 0 for cell in open_starting_cells}
    cells_to_check = list(open_starting_cells)

    for row, column in cells_to_check:
        for neighbour in (
            (row - 1, column),
            (row, column + 1),
            (row + 1, column),
            (row, column - 1),
        ):
            neighbour_row, neighbour_column = neighbour
            if (
                0 <= neighbour_row < grid_height
                and 0 <= neighbour_column < grid_width
                and grid[neighbour_row][neighbour_column] == '.'
                and neighbour not in distances
            ):
                distances[neighbour] = distances[(row, column)] + 1
                cells_to_check.append(neighbour)

    return distances


# Summarize travel through a room before any recursive expansion.
def get_mundane_metrics(grid: list[str]) -> RoomMetrics:
    # Measure paths through one actual room, including all of its edge openings.
    grid_size = len(grid)
    port_cells = get_port_cells(grid_size)
    distances_between_ports = []
    for port in port_cells:
        distances = get_grid_distances(grid, [port])
        distances_between_ports.append(
            [distances.get(other_port, math.inf) for other_port in port_cells]
        )

    edge_cells = (
        [(0, column) for column in range(grid_size)],
        [(row, grid_size - 1) for row in range(grid_size)],
        [(grid_size - 1, column) for column in range(grid_size)],
        [(row, 0) for row in range(grid_size)],
    )
    distances_from_edges = []
    for side_cells in edge_cells:
        open_side_cells = [cell for cell in side_cells if grid[cell[0]][cell[1]] == '.']
        distances = get_grid_distances(grid, open_side_cells)
        distances_from_edges.append(
            [distances.get(port, math.inf) for port in port_cells]
        )

    room_metrics = distances_between_ports, distances_from_edges
    return room_metrics


# Give each room portal a unique index in the combined graph.
def get_node_index(room_row: int, room_column: int, side: int, grid_size: int) -> int:
    return (room_row * grid_size + room_column) * 4 + side


# Add a two-way weighted connection between graph nodes.
def add_connection(graph: list[list[tuple[int, Distance]]], first: int, second: int, steps: Distance):
    graph[first].append((second, steps))
    graph[second].append((first, steps))


# Connect child-room summaries into one weighted graph for their parent room.
def get_room_graph(
    recursive_grid: list[str],
    room_metrics: dict[str, RoomMetrics],
) -> list[list[tuple[int, Distance]]]:
    # A node is one of a child's four portals. Internal weighted edges summarize
    # travel through that child; unit edges join portals of adjacent children.
    grid_size = len(recursive_grid)
    graph = [[] for _ in range(grid_size * grid_size * 4)]

    for room_row in range(grid_size):
        for room_column in range(grid_size):
            room_name = recursive_grid[room_row][room_column]
            child_distances, _ = room_metrics[room_name]
            for first_side in range(4):
                for second_side in range(first_side + 1, 4):
                    steps = child_distances[first_side][second_side]
                    if steps < math.inf:
                        add_connection(
                            graph,
                            get_node_index(room_row, room_column, first_side, grid_size),
                            get_node_index(room_row, room_column, second_side, grid_size),
                            steps,
                        )

            if room_column < grid_size - 1:
                add_connection(
                    graph,
                    get_node_index(room_row, room_column, right, grid_size),
                    get_node_index(room_row, room_column + 1, left, grid_size),
                    1,
                )
            if room_row < grid_size - 1:
                add_connection(
                    graph,
                    get_node_index(room_row, room_column, down, grid_size),
                    get_node_index(room_row + 1, room_column, up, grid_size),
                    1,
                )

    return graph


# Run Dijkstra from several starting nodes and keep each node's cheapest distance.
def get_graph_distances(graph: list[list[tuple[int, Distance]]],
                        starting_nodes: list[tuple[int, Distance]]) -> list[Distance]:
    distances: list[Distance] = [math.inf] * len(graph)
    nodes_to_check = []

    for node, steps in starting_nodes:
        if steps < distances[node]:
            distances[node] = steps
            heappush(nodes_to_check, (steps, node))

    while nodes_to_check:
        steps, node = heappop(nodes_to_check)
        if steps != distances[node]:
            continue

        for neighbour, edge_steps in graph[node]:
            new_steps = steps + edge_steps
            if new_steps < distances[neighbour]:
                distances[neighbour] = new_steps
                heappush(nodes_to_check, (new_steps, neighbour))

    return distances


# Use the child-room graph to summarize travel through a recursively expanded room.
def get_recursive_metrics(recursive_grid: list[str], room_metrics: dict[str, RoomMetrics]) -> RoomMetrics:
    graph = get_room_graph(recursive_grid, room_metrics)
    grid_size = len(recursive_grid)
    middle = grid_size // 2
    last = grid_size - 1
    parent_port_nodes = (
        get_node_index(0, middle, up, grid_size),
        get_node_index(middle, last, right, grid_size),
        get_node_index(last, middle, down, grid_size),
        get_node_index(middle, 0, left, grid_size),
    )

    # Find the shortest route between each pair of parent-level center portals.
    distances_between_ports = []
    for port_node in parent_port_nodes:
        distances = get_graph_distances(graph, [(port_node, 0)])
        distances_between_ports.append(
            [distances[other_port] for other_port in parent_port_nodes]
        )

    # A recursive room has many boundary openings, not just its center portal.
    # Summarize the cheapest route from any opening on each side to each center portal.
    edge_sides = (
        [(0, room_column) for room_column in range(grid_size)],
        [(room_row, last) for room_row in range(grid_size)],
        [(last, room_column) for room_column in range(grid_size)],
        [(room_row, 0) for room_row in range(grid_size)],
    )
    distances_from_edges = []
    for side, edge_rooms in enumerate(edge_sides):
        starting_nodes: list[tuple[int, Distance]] = []
        for room_row, room_column in edge_rooms:
            room_name = recursive_grid[room_row][room_column]
            _, child_edge_distances = room_metrics[room_name]
            child_node = room_row * grid_size + room_column
            for child_port, steps in enumerate(child_edge_distances[side]):
                if steps < math.inf:
                    starting_nodes.append((child_node * 4 + child_port, steps))

        distances = get_graph_distances(graph, starting_nodes)
        distances_from_edges.append(
            [distances[port_node] for port_node in parent_port_nodes]
        )

    room_metrics = distances_between_ports, distances_from_edges
    return room_metrics


# Find the cheapest route from any open cell on the left edge to the right edge.
def get_shortest_route(recursive_grid: list[str], room_metrics: dict[str, RoomMetrics]) -> int:
    graph = get_room_graph(recursive_grid, room_metrics)
    grid_size = len(recursive_grid)
    starting_nodes: list[tuple[int, Distance]] = []
    ending_nodes: list[tuple[int, Distance]] = []

    # The route may begin/end at any open cell on the outside edge, so seed
    # every boundary room using its any-opening-to-portal distance summary.
    for room_row in range(grid_size):
        left_room = recursive_grid[room_row][0]
        _, left_edge_distances = room_metrics[left_room]
        left_node = get_node_index(room_row, 0, 0, grid_size)
        starting_nodes.extend(
            (left_node + port, steps)
            for port, steps in enumerate(left_edge_distances[left])
            if steps < math.inf
        )

        right_room = recursive_grid[room_row][grid_size - 1]
        _, right_edge_distances = room_metrics[right_room]
        right_node = get_node_index(room_row, grid_size - 1, 0, grid_size)
        ending_nodes.extend(
            (right_node + port, steps)
            for port, steps in enumerate(right_edge_distances[right])
            if steps < math.inf
        )

    distances = get_graph_distances(graph, starting_nodes)
    shortest_route = min(distances[node] + steps for node, steps in ending_nodes)
    return int(shortest_route)


# Build the room summaries for the requested number of recursive rounds and solve.
def solve_puzzle(data: list[str], recursive_rounds: int = 8, start: str = 'T') -> int:
    recursive_grids, mundane_grids = process_rooms(data)
    room_metrics = {
        room_name: get_mundane_metrics(grid)
        for room_name, grid in mundane_grids.items()
    }

    # Each round replaces every room label by its recursive grid.
    for _ in range(recursive_rounds):
        room_metrics = {
            room_name: get_recursive_metrics(recursive_grid, room_metrics)
            for room_name, recursive_grid in recursive_grids.items()
        }

    # The configured start room's recursive grid is the outer layout.
    shortest_route = get_shortest_route(recursive_grids[start], room_metrics)
    return shortest_route


# Load one input, solve it, and include a few details about that dataset.
def run_all(example_run: Union[int, bool]):
    data = ProcessInput(example_run=example_run, day=12, year=2026).data

    result_part1 = solve_puzzle(data, 8, 'T')
    result_part2 = 'Merry Christmas'

    recursive_grids, _ = process_rooms(data)
    grid_size = len(next(iter(recursive_grids.values())))

    extra_out = {
        'Number of rooms': len(recursive_grids),
        'Room grid dimensions': f'{grid_size}x{grid_size}',
    }
    return result_part1, result_part2, extra_out


if __name__ == '__main__':
    run_day(run_all, [1])
