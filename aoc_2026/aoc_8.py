from typing import Union
from math import isqrt

from util.util import ProcessInput, run_day


def get_password_recursive(seed, start, length):
    # Return a password using a zero-based start index, without building this_str

    if length <= 0:
        return ""

    n = len(seed)
    if start < n:
        n_here: int = min(length, n - start)
        pass_here = seed[start:start + n_here]
        pass_next = get_password_recursive(seed, n, length - n_here)
        return pass_here + pass_next

    # Find which chunk the start index will be in - can be approximated using a sqrt which will be 1 off at most
    start_after_append = start - n + 1
    chunk_number = (isqrt(8 * start_after_append + 1) - 1) // 2
    if chunk_number * (chunk_number + 1) // 2 < start_after_append:
        chunk_number += 1  # Correct if first try was off

    # Find chunk details: start index of chunk, where in chunk the start is, and how much of pass will be in chunk
    chunk_start = n + chunk_number * (chunk_number - 1) // 2
    offset = start - chunk_start
    n_here: int = min(length, chunk_number - offset)

    # The requested chunk portion maps to this earlier range, in reverse.
    source_start = 2 * chunk_number - 1 - (offset + n_here)
    source_end = 2 * chunk_number - 1 - offset
    pass_here = get_password_recursive(seed, source_start, source_end - source_start)[::-1]
    pass_next = get_password_recursive(seed, start + n_here, length - n_here)
    return pass_here + pass_next


def get_password(seed, start, length):
    # Original part 1 solution to unlock part 2
    this_str = seed
    ind = 0
    this_length = 0
    while len(this_str) < start+length:
        this_length += 1
        this_str += "".join(reversed(this_str[ind:ind+this_length]))
        ind += 1
    return this_str[start-1:start-1+length]


def run_all(example_run: Union[int, bool]):

    data = ProcessInput(example_run=example_run, day=8, year=2026).data

    seed = data[0].split(' ',1)[1]
    start = int(data[1].rsplit(' ', 1)[1])
    length = int(data[2].rsplit(' ', 1)[1])

    result_part1 = get_password_recursive(seed, start - 1, length)
    result_part2 = get_password_recursive(seed, start + 100000000000000 - 1, length)

    extra_out = {'Seed': seed,
                 'Start index': start,
                 'Pass length': length}

    return result_part1, result_part2, extra_out


if __name__ == "__main__":
    run_day(run_all, [1])
