from collections import defaultdict
from typing import Union
from util.util import ProcessInput, run_day


def process_input(data: list[str]) -> tuple[dict[int, list[int]], list[int]]:
    # Find the corners by first identifying number of neighbors. Also find all neighbors for each point.
    raw_dict: dict[int, list[int]] = defaultdict(list)
    number_neighbours = defaultdict(int)
    for row in data:
        i, neighbours = row.split('-')
        neighbours = neighbours.split(',')
        number_neighbours[int(i)] += len(neighbours)
        for x in neighbours:
            number_neighbours[int(x)] += 1
            raw_dict[int(x)].append(int(i))
        raw_dict[int(i)].extend([int(x) for x in neighbours])
    corners = [key for key, val in number_neighbours.items() if val == 2]
    return raw_dict, corners


def get_corner_distances(neighbours_dict, corner: int):
    corner_distances = {corner: 0}
    queue = [corner]
    queue_index = 0
    while queue_index < len(queue):
        node = queue[queue_index]
        queue_index += 1
        for neighbour in neighbours_dict[node]:
            if neighbour not in corner_distances:
                corner_distances[neighbour] = corner_distances[node] + 1
                queue.append(neighbour)
    return corner_distances


def get_raw_coordinates(corners, corner_distances, dim):
    # With 2 corners on 1 side and all distances to them, we can reconstruct all relative (raw) coordinates
    first_corner, second_corner = corners[0], corners[1]
    if corner_distances[first_corner][second_corner] != dim - 1:
        second_corner = corners[2]
    raw_coords, middle_light = {}, None
    middle = (dim - 1) // 2
    for key in corner_distances[first_corner].keys():
        x = (corner_distances[first_corner][key] - corner_distances[second_corner][key] + dim - 1) // 2
        y = corner_distances[first_corner][key] - x
        raw_coords[key] = (x, y)

        if (x, y) == (middle, middle):
            middle_light = key
    return raw_coords, middle_light


def find_matching_translation(raw_coords, anchor_ids, anchor_coords, translation_options, target):
    for x_factor, xy_factor, yx_factor, y_factor in translation_options:
        oriented_anchors = []
        for anchor in anchor_ids:
            x, y = raw_coords[anchor]
            oriented_anchors.append((
                x_factor * x + xy_factor * y,
                yx_factor * x + y_factor * y,
            ))

        translation = (
            anchor_coords[0][0] - oriented_anchors[0][0],
            anchor_coords[0][1] - oriented_anchors[0][1],
        )
        if all(
            (x + translation[0], y + translation[1]) == expected
            for (x, y), expected in zip(oriented_anchors, anchor_coords)
        ):
            x, y = raw_coords[target]
            return (
                x_factor * x + xy_factor * y + translation[0],
                yx_factor * x + y_factor * y + translation[1],
            )
    raise ValueError("No grid orientation and translation matches all anchors")


def run_all(example_run: Union[int, bool]):

    data = ProcessInput(example_run=example_run, day=6, year=2026).data
    neighbours_dict, corners = process_input(data)

    # Find all distances to 3 of the corners
    corner_distances = {corner: get_corner_distances(neighbours_dict, corner) for corner in corners[:3]}

    # Identify center point by finding point with equal distance to 3 of the corners - old solution since we get if from part 2 now
    dim = int(len(neighbours_dict) ** 0.5)
    # centerpoint = None
    # for key in neighbours_dict.keys():
    #     if all(corner_distances[corner][key] == dim - 1 for corner in corners[:3]):
    #         centerpoint = key
    #         break

    # Set up input and goals for part 2
    result_part2 = "TODO"
    anchor_ids = (1, 2, 3)
    anchor_coords = [(11, 20), (10, 22), (12, 20)] if example_run else [(47,30), (29, 59), (56, 35)]
    target = 7 if example_run else 2026

    # Get raw coordinates, of each point relative to others
    raw_coords, centerpoint = get_raw_coordinates(corners, corner_distances, dim)

    # Setup all translation options - for 1 of them the points will match (this includes flipping, rotating, etc)
    translation_options = (
        (1, 0, 0, 1),
        (1, 0, 0, -1),
        (-1, 0, 0, 1),
        (-1, 0, 0, -1),
        (0, 1, 1, 0),
        (0, 1, -1, 0),
        (0, -1, 1, 0),
        (0, -1, -1, 0),
    )

    result_part1 = centerpoint
    result_part2 = find_matching_translation(raw_coords, anchor_ids, anchor_coords, translation_options, target)

    extra_out = {
        'Number of rows in input': len(data),
        'Number of lights': len(neighbours_dict),
        'Grid side length': dim,
        'Corner light ids': corners
    }

    return result_part1, result_part2, extra_out


if __name__ == "__main__":
    run_day(run_all, [1])
