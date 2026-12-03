from typing import Union
from util.util import ProcessInput, run_day


def run_all(example_run: Union[int, bool]):

    data = ProcessInput(example_run=example_run, day=3, year=2026).data

    count = 0
    pts = [(x, y) for x in range(len(data)) for y in range(len(data[0])) if data[x][y] == '#']

    # First implement: misread but this finds any rectangle
    for i, pt in enumerate(pts):
        for j, pt2 in enumerate(pts[i+1:]):
            if pt2[0] != pt[0]:
                break
            for k, pt3 in enumerate(pts[i+j+2:]):
                if pt3[1] == pt[1]:
                    if (pt3[0], pt2[1]) in pts:
                        count += 1

    count = 0
    for i, pt in enumerate(pts):
        for j, pt2 in enumerate(pts[i+1:]):
            if pt2[0] != pt[0]:
                break
            width = pt2[1] - pt[1]
            if (pt[0] + width, pt[1]) in pts and (pt[0] + width, pt2[1]) in pts:
                count += 1

    result_part1 = count

    count = 0
    for i, pt in enumerate(pts):
        for j, pt2 in enumerate(pts[i+1:]):
            step = (pt2[0] - pt[0], pt2[1] - pt[1])
            if (pt[0] + step[1], pt[1] - step[0]) in pts and (pt2[0] + step[1], pt2[1] - step[0]) in pts:
                count += 1

    result_part2 = count // 2

    extra_out = {'Number of rows in input': len(data)}  # TODO: create dict of additional things to have them printed

    return result_part1, result_part2, extra_out


if __name__ == "__main__":
    run_day(run_all, [1, 2, 3, 4, 5, 6, 7, 8])
