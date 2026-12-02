from collections import Counter
from typing import Union
from util.util import ProcessInput, run_day


def run_all(example_run: Union[int, bool]):

    data = ProcessInput(example_run=example_run, day=2, year=2026).data
    print(data)

    cyc = 'roygbv'
    for row in data:
        pos = 0
        count = 0

        for el in row:
            new = cyc.find(el)
            step = (new - pos) % len(cyc)
            step = len(cyc) if step == 0 else step
            count += step
            pos = new
        result_part1 = count
        print(count)
        pos = 0
        count = 0
        row = 'r' * row.count('r') + 'v' * row.count('v') + 'b' * row.count('b') + 'g' * row.count('g') + 'y' * row.count('y') + 'o' * row.count('o')
        for el in row:
            new = cyc.find(el)
            step = (new - pos) % len(cyc)
            step = len(cyc) if step == 0 else step
            count += step
            pos = new
        print(count)
        result_part2 = count

    extra_out = {'Number of rows in input': len(data)}  # TODO: create dict of additional things to have them printed

    return result_part1, result_part2, extra_out


if __name__ == "__main__":
    run_day(run_all, [1])
