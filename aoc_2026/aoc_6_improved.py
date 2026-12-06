from collections import defaultdict
from typing import Union

from util.util import ProcessInput, run_day


def process_input(data: list[str]) -> tuple[dict[int, list[int]], list[int]]:
    neighbours_dict: dict[int, list[int]] = defaultdict(list)
    for row in data:
        node, neighbours = row.split("-", 1)
        node = int(node)
        neighbours = [int(neighbour) for neighbour in neighbours.split(",")]
        neighbours_dict[node].extend(neighbours)
        for neighbour in neighbours:
            neighbours_dict[neighbour].append(node)

    corners = [node for node, neighbours in neighbours_dict.items() if len(neighbours) == 2]
    return neighbours_dict, corners


def get_corner_distances(neighbours_dict: dict[int, list[int]], corner: int) -> dict[int, int]:
    corner_distances = {corner: 0}
    queue = [corner]
    queue_index = 0
    while queue_index < len(queue):
        node = queue[queue_index]
        queue_index += 1
        distance = corner_distances[node] + 1
        for neighbour in neighbours_dict[node]:
            if neighbour not in corner_distances:
                corner_distances[neighbour] = distance
                queue.append(neighbour)
    return corner_distances


def get_raw_coordinates(corners, corner_distances, dim, anchor_ids, target):
    first_corner, second_corner = corners[0], corners[1]
    if corner_distances[first_corner][second_corner] != dim - 1:
        second_corner = corners[2]

    middle = (dim - 1) // 2
    anchor_ids = set(anchor_ids)
    raw_anchor_coords = {}
    raw_target_coords = None
    middle_light = None
    for node, first_distance in corner_distances[first_corner].items():
        x = (
            first_distance
            - corner_distances[second_corner][node]
            + dim - 1
        ) // 2
        y = first_distance - x

        if x == middle and y == middle:
            middle_light = node
        if node in anchor_ids:
            raw_anchor_coords[node] = (x, y)
        if node == target:
            raw_target_coords = (x, y)

    return raw_anchor_coords, raw_target_coords, middle_light


def find_matching_translation(
    raw_anchor_coords,
    anchor_ids,
    anchor_coords,
    transform_options,
    target_coords,
):
    for x_from_x, x_from_y, y_from_x, y_from_y in transform_options:
        oriented_anchors = []
        for anchor in anchor_ids:
            x, y = raw_anchor_coords[anchor]
            oriented_anchors.append((
                x_from_x * x + x_from_y * y,
                y_from_x * x + y_from_y * y,
            ))

        translation = (
            anchor_coords[0][0] - oriented_anchors[0][0],
            anchor_coords[0][1] - oriented_anchors[0][1],
        )
        if all(
            (x + translation[0], y + translation[1]) == expected
            for (x, y), expected in zip(oriented_anchors, anchor_coords)
        ):
            x, y = target_coords
            return (
                x_from_x * x + x_from_y * y + translation[0],
                y_from_x * x + y_from_y * y + translation[1],
            )
    raise ValueError("No grid orientation and translation matches all anchors")


def run_all(example_run: Union[int, bool]):
    data = ProcessInput(example_run=example_run, day=6, year=2026).data
    neighbours_dict, corners = process_input(data)
    dim = int(len(neighbours_dict) ** 0.5)
    anchor_ids = (1, 2, 3)
    anchor_coords = (
        [(11, 20), (10, 22), (12, 20)]
        if example_run
        else [(47, 30), (29, 59), (56, 35)]
    )
    target = 7 if example_run else 2026

    corner_distances = {
        corner: get_corner_distances(neighbours_dict, corner)
        for corner in corners[:3]
    }
    raw_anchor_coords, raw_target_coords, centerpoint = get_raw_coordinates(
        corners,
        corner_distances,
        dim,
        anchor_ids,
        target,
    )

    # Each option is [[x_from_x, x_from_y], [y_from_x, y_from_y]].
    # Its columns are the images of the original x and y axes, respectively.
    # A column of (1, 0), (-1, 0), (0, 1), or (0, -1) maps that axis to +x, -x, +y, or -y.
    transform_options = (
        (1, 0, 0, 1),  # x -> +x, y -> +y: identity
        (1, 0, 0, -1),  # x -> +x, y -> -y: reflect across x-axis
        (-1, 0, 0, 1),  # x -> -x, y -> +y: reflect across y-axis
        (-1, 0, 0, -1),  # x -> -x, y -> -y: rotate 180 degrees
        (0, 1, 1, 0),  # x -> +y, y -> +x: reflect across y = x
        (0, 1, -1, 0),  # x -> -y, y -> +x: rotate 90 degrees clockwise
        (0, -1, 1, 0),  # x -> +y, y -> -x: rotate 90 degrees counterclockwise
        (0, -1, -1, 0),  # x -> -y, y -> -x: reflect across y = -x
    )

    result_part1 = centerpoint
    result_part2 = find_matching_translation(
        raw_anchor_coords,
        anchor_ids,
        anchor_coords,
        transform_options,
        raw_target_coords,
    )
    extra_out = {
        "Number of rows in input": len(data),
        "Number of lights": len(neighbours_dict),
        "Grid side length": dim,
        "Corner light ids": corners,
    }
    return result_part1, result_part2, extra_out


if __name__ == "__main__":
    run_day(run_all, [1])
