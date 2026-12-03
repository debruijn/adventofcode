from itertools import combinations
from typing import Union
from util.util import ProcessInput, run_day


def run_all(example_run: Union[int, bool]):

    data = ProcessInput(example_run=example_run, day=3, year=2026).data

    pts = [(x, y) for x in range(len(data)) for y in range(len(data[0])) if data[x][y] == '#']
    count1, count2 = 0, 0

    for pt, pt2 in combinations(pts, 2):
        if pt2[1] <= pt[1]:
            continue
        step = (pt2[0] - pt[0], pt2[1] - pt[1])
        if (pt[0] + step[1], pt[1] - step[0]) in pts and (pt2[0] + step[1], pt2[1] - step[0]) in pts:
            count2 += 1
            if step[0] == 0:
                count1 += 1

    result_part1 = count1
    result_part2 = count2

    extra_out = {'Dimensions of input': (len(data), len(data[0])),
                 'Number of points': len(pts)}

    return result_part1, result_part2, extra_out


if __name__ == "__main__":
    run_day(run_all, [1, 2, 3, 4, 5, 6, 7, 8])
