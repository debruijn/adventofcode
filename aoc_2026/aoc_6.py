from collections import defaultdict
from typing import Union
from util.util import ProcessInput, run_day


def run_all(example_run: Union[int, bool]):

    data = ProcessInput(example_run=example_run, day=6, year=2026).data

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

    # Find all distances to 3 of the corners
    corner_distances = {}
    for corner in corners[:3]:
        corner_distances[corner] = {corner: 0}
        queue = [corner]
        queue_index = 0
        while queue_index < len(queue):
            node = queue[queue_index]
            queue_index += 1
            for neighbour in raw_dict[node]:
                if neighbour not in corner_distances[corner]:
                    corner_distances[corner][neighbour] = corner_distances[corner][node] + 1
                    queue.append(neighbour)

    # Identify center point by finding point with equal distance to 3 of the corners
    found = None
    dim = int(len(number_neighbours) ** 0.5)
    for key in raw_dict.keys():
        if all(corner_distances[corner][key] == dim - 1 for corner in corners[:3]):
            found = key
            break

    result_part1 = found
    result_part2 = "TODO"

    # Set up input and goals for part 2
    anchor_ids = (1, 2, 3)
    anchor_coords = [(11, 20), (10, 22), (12, 20)] if example_run else [(47,30), (29, 59), (56, 35)]
    target = 7 if example_run else 2026

    # With 2 corners on 1 side and all distances to them, we can reconstruct all relative (raw) coordinates
    first_corner, second_corner = corners[0], corners[1]
    if corner_distances[first_corner][second_corner] != dim - 1:
        second_corner = corners[2]

    raw_coords = {}
    for node in raw_dict:
        x = (corner_distances[first_corner][node] - corner_distances[second_corner][node] + dim - 1) // 2
        y = corner_distances[first_corner][node] - x
        raw_coords[node] = (x, y)

    # Go over all translation options until 1 fits the coordinates (after shifting 1 to match for sure).
    translation_option = (
        (1, 0, 0, 1),
        (1, 0, 0, -1),
        (-1, 0, 0, 1),
        (-1, 0, 0, -1),
        (0, 1, 1, 0),
        (0, 1, -1, 0),
        (0, -1, 1, 0),
        (0, -1, -1, 0),
    )

    for x_factor, xy_factor, yx_factor, y_factor in translation_option:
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
            result_part2 = (
                x_factor * x + xy_factor * y + translation[0],
                yx_factor * x + y_factor * y + translation[1],
            )
            break

    extra_out = {
        'Number of rows in input': len(data),
        'Number of lights': len(raw_dict),
        'Grid side length': dim,
        'Corner light ids': corners,
        'Adjacent corners used': (first_corner, second_corner),
        'Raw anchor coordinates': {
            anchor: raw_coords[anchor] for anchor in anchor_ids
        },
    }

    return result_part1, result_part2, extra_out


if __name__ == "__main__":
    run_day(run_all, [1])
