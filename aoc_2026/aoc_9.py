from itertools import product
from typing import Union
from util.util import ProcessInput, run_day


val_map = {'|': 2, '-': 3, 'F': 5, '7': 7, 'L': 11, 'J': 13, '.': 0, '#': 0}


def get_printtime(data: list[list[str]]):
    total = 0
    for i, row in enumerate(data):
        for j, el in enumerate(row):
            total += (1 + i + 1000*j) * val_map[el]
    return total


def print_data(data):
    for row in data:
        print("".join(x for x in row))


def reduce_grid(data):
    n, m = len(data), len(data[0])
    this_time = get_printtime(data)
    last_time = 0
    while this_time != last_time:
        last_time = this_time

        for i, row in enumerate(data):
            for j, el in enumerate(row):
                # If already known/obstructed: go ahead
                if el != '.':
                    continue

                # If in corner: place!
                if i == 0 and j == 0:
                    data[i][j] = 'F'
                    continue
                if i == 0 and j == m-1:
                    data[i][j] = '7'
                    continue
                if i == n-1 and j == 0:
                    data[i][j] = 'L'
                    continue
                if i == n-1 and j == m-1:
                    data[i][j] = 'J'
                    continue

                # If on side and 1 is obstructed: place!
                if i == 0:
                    if row[j-1] in '#7':
                        data[i][j] = 'F'
                    if row[j+1] in '#F':
                        data[i][j] = '7'
                    if data[i+1][j] in '#-F7':
                        data[i][j] = '-'
                elif i == n-1:
                    if row[j - 1] in '#J':
                        data[i][j] = 'L'
                    if row[j + 1] in '#L':
                        data[i][j] = 'J'
                    if data[i - 1][j] in '#-LJ':
                        data[i][j] = '-'
                elif j == 0:
                    if data[i-1][j] in '#L':
                        data[i][j] = 'F'
                    if data[i+1][j] in '#F':
                        data[i][j] = 'L'
                    if row[j+1] in '#LF|':
                        data[i][j] = '|'
                elif j == m-1:
                    if data[i-1][j] in '#J':
                        data[i][j] = '7'
                    if data[i+1][j] in '#7':
                        data[i][j] = 'J'
                    if row[j-1] in '#7J|':
                        data[i][j] = '|'
                else: # If in middle and obstructed twice
                    if row[j-1] in '#J7|' and row[j+1] in '#LF|':
                        data[i][j] = '|'
                    if row[j-1] in '#J7|' and data[i-1][j] in '#JL-':
                        data[i][j] = 'F'
                    if row[j-1] in '#J7|' and data[i+1][j] in '#F7-':
                        data[i][j] = 'L'
                    if data[i+1][j] in '#F7-' and data[i-1][j] in '#JL-':
                        data[i][j] = '-'
                    if data[i+1][j] in '#F7-' and row[j+1] in '#LF|':
                        data[i][j] = 'J'
                    if data[i-1][j] in '#JL-' and row[j+1] in '#LF|':
                        data[i][j] = '7'

                # If on side and connecting
                if i == 0:
                    if row[j-1] in '-F' and row[j+1] in '-7':
                        data[i][j] = '-'
                    if row[j-1] in '-F' and data[i+1][j] in '|JL':
                        data[i][j] = '7'
                    if data[i+1][j] in '|JL' and row[j+1] in '-7':
                        data[i][j] = 'F'
                if i == n-1:
                    if row[j-1] in '-L' and row[j+1] in '-J':
                        data[i][j] = '-'
                    if row[j-1] in '-L' and data[i-1][j] in '|7F':
                        data[i][j] = 'J'
                    if data[i-1][j] in '|7F' and row[j+1] in '-J':
                        data[i][j] = 'L'
                if j == 0:
                    if data[i-1][j] in '|F' and data[i+1][j] in '|L':
                        data[i][j] = '|'
                    if data[i-1][j] in '|F' and row[j+1] in '-7J':
                        data[i][j] = 'L'
                    if row[j+1] in '-7J' and data[i+1][j] in '|L':
                        data[i][j] = 'F'
                if j == m-1:
                    if data[i-1][j] in '|7' and data[i+1][j] in '|J':
                        data[i][j] = '|'
                    if data[i-1][j] in '|7' and row[j-1] in '-LF':
                        data[i][j] = 'J'
                    if row[j-1] in '-LF' and data[i+1][j] in '|J':
                        data[i][j] = '7'
                if 0 < i < n-1 and 0 < j < m-1:  # if in middle and connecting
                    if row[j-1] in '-LF' and row[j+1] in '-J7':
                        data[i][j] = '-'
                    if row[j-1] in '-LF' and data[i-1][j] in '|F7':
                        data[i][j] = 'J'
                    if row[j-1] in '-LF' and data[i+1][j] in '|JL':
                        data[i][j] = '7'
                    if data[i+1][j] in '|JL' and data[i-1][j] in '|F7':
                        data[i][j] = '|'
                    if data[i+1][j] in '|JL' and row[j+1] in '-J7':
                        data[i][j] = 'F'
                    if data[i-1][j] in '|F7' and row[j+1] in '-J7':
                        data[i][j] = 'L'
        this_time = get_printtime(data)
    return data


def get_options(data: list[list[str]], i: int, j: int) -> set[str]:
    n, m = len(data), len(data[0])
    if data[i][j] == '#':
        return set()

    try_options = {data[i][j]} if data[i][j] != '.' else set('|-F7LJ')
    if i == 0 or data[i - 1][j] == '#':
        try_options = {el for el in try_options if el not in '|LJ'}
    elif data[i - 1][j] != '.':
        try_options = {
            el for el in try_options
            if (el in '|LJ') == (data[i - 1][j] in '|F7')
        }

    if i == n - 1 or data[i + 1][j] == '#':
        try_options = {el for el in try_options if el not in '|F7'}
    elif data[i + 1][j] != '.':
        try_options = {
            el for el in try_options
            if (el in '|F7') == (data[i + 1][j] in '|LJ')
        }

    if j == 0 or data[i][j - 1] == '#':
        try_options = {el for el in try_options if el not in '-J7'}
    elif data[i][j - 1] != '.':
        try_options = {
            el for el in try_options
            if (el in '-J7') == (data[i][j - 1] in '-FL')
        }

    if j == m - 1 or data[i][j + 1] == '#':
        try_options = {el for el in try_options if el not in '-FL'}
    elif data[i][j + 1] != '.':
        try_options = {
            el for el in try_options
            if (el in '-FL') == (data[i][j + 1] in '-J7')
        }

    return try_options


def can_make_circuit(data: list[list[str]], trace_options: list[list[set[str]]]) -> bool:
    # Check if this is a circuit: no conflicts and all cells visited.
    n, m = len(data), len(data[0])
    cells_to_check = next(
        ((i, j) for i, j in product(range(n), range(m)) if data[i][j] != '#'),
        None,
    )
    if cells_to_check is None:
        return False
    cells_to_check = [cells_to_check]

    visited_cells = set()
    while cells_to_check:
        i, j = cells_to_check.pop()
        if (i, j) in visited_cells:
            continue
        visited_cells.add((i, j))

        if i > 0 and any(
            el in '|LJ' and other_el in '|F7'
            for el in trace_options[i][j]
            for other_el in trace_options[i - 1][j]
        ):
            cells_to_check.append((i - 1, j))
        if i < n - 1 and any(
            el in '|F7' and other_el in '|LJ'
            for el in trace_options[i][j]
            for other_el in trace_options[i + 1][j]
        ):
            cells_to_check.append((i + 1, j))
        if j > 0 and any(
            el in '-J7' and other_el in '-FL'
            for el in trace_options[i][j]
            for other_el in trace_options[i][j - 1]
        ):
            cells_to_check.append((i, j - 1))
        if j < m - 1 and any(
            el in '-FL' and other_el in '-J7'
            for el in trace_options[i][j]
            for other_el in trace_options[i][j + 1]
        ):
            cells_to_check.append((i, j + 1))

    return len(visited_cells) == sum(
        data[i][j] != '#' for i, j in product(range(n), range(m))
    )


def find_solution(data: list[list[str]]) -> list[list[str]] | None:
    n, m = len(data), len(data[0])
    data = reduce_grid(data)

    # Check if there are unfilled cases without any options left
    find_options = [
        [get_options(data, i, j) for j in range(m)]
        for i in range(n)
    ]
    for i, j in product(range(n), range(m)):
        if data[i][j] != '#' and not find_options[i][j]:
            return None

    # Check if the current state is still solvable
    if not can_make_circuit(data, find_options):
        return None

    # Everything filled in - let's return!
    if all(data[i][j] != '.' for i, j in product(range(n), range(m))):
        return data

    # Find first coordinates with 2 options
    i, j = next(
        (i, j)
        for i, j in product(range(n), range(m))
        if data[i][j] == '.' and len(find_options[i][j]) == 2
    )
    try_options = sorted(find_options[i][j])

    # Try one option - it works, great; if not, we know the other must be correct if this branch is correct
    try_data = [row.copy() for row in data]
    try_data[i][j] = try_options[0]
    try_data = find_solution(try_data)
    if try_data is not None:
        return try_data

    data[i][j] = try_options[1]
    return find_solution(data)


def run_all(example_run: Union[int, bool]):

    data = ProcessInput(example_run=example_run, day=9, year=2026).data

    data = [[el for el in row] for row in data]

    data = reduce_grid(data)
    result_part1 = get_printtime(data)

    data = find_solution(data)
    assert data is not None
    result_part2 = get_printtime(data)

    extra_out = {
        'Dimension of input': (len(data), len(data[0])),
        'Number blocked': sum([sum([x == '#' for x in row]) for row in data])
    }

    return result_part1, result_part2, extra_out


if __name__ == "__main__":
    run_day(run_all, [1, 2, 3])
