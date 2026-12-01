from functools import reduce
from typing import Union
from util.util import ProcessInput, run_day
from collections import Counter

def run_all(example_run: Union[int, bool]):

    data = ProcessInput(example_run=example_run, day=1, year=2026).as_int().data
    counter = Counter(data)

    k = 3  # nr needed
    res = counter.most_common(k)  # knowing about part 2, we technically don't need to get the most common here
    # initial solution: hardcoded first 3
    result_part1 = reduce(lambda x, y: x * y, [item[0] for item in res])

    n = len(counter)
    res = counter.most_common(n)
    # initial solution: hardcoded last 3
    result_part2 = reduce(lambda x, y: x * y, [item[0] for item in res[-3:]])

    extra_out = {'Number of items in crates': len(data),
                 'Number of unique items in crates': n,
                 'Most common count': res[0][1],
                 'Least common count': res[n-1][1]}

    return result_part1, result_part2, extra_out


if __name__ == "__main__":
    run_day(run_all, [1])
