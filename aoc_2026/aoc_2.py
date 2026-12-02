from typing import Union
from util.util import ProcessInput, run_day


def run_one_program(data: str, cyc: str) -> int:
    pos, count = 0, 0
    for el in data:
        new = cyc.find(el)
        count += (new - pos - 1) % len(cyc) + 1
        pos = new
    return count


def run_all(example_run: Union[int, bool]):

    data = ProcessInput(example_run=example_run, day=2, year=2026).data[0]
    cycle = 'roygbv'

    result_part1 = run_one_program(data, cycle)
    # Originally hardcoded the adjusted data for part 2 like this:
    # data_adj = 'r' * data.count('r') + 'v' * data.count('v') + 'b' * data.count('b') + 'g' * data.count('g') + 'y' * data.count('y') + 'o' * data.count('o')
    # For part 2 the maximum step is (1) to always repeat, (2) to go to the previous color next
    data_adj = ''.join(x * data.count(x) for x in 'r' + cycle[:0:-1])
    result_part2 = run_one_program(data_adj, cycle)

    extra_out = {'Given input': data,
                 'Number of colors in program': len(data)}

    return result_part1, result_part2, extra_out


if __name__ == "__main__":
    run_day(run_all, [1,2,3,4,5,6,7])
