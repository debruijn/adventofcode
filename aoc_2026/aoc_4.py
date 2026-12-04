from typing import Union
from util.util import ProcessInput, run_day


def find_len_shortest_sequence(pattern: str) -> int:

    for len_seq in range(1, len(pattern) + 1):
        slots: list[str|None] = [None] * len_seq

        for i, char in enumerate(pattern):
            if char == "?":
                continue

            slot = i % len_seq
            previous = slots[slot]
            if previous is not None and previous != char:
                break  # Stop this len_seq candidate if there is a violation: we already require another char

            slots[slot] = char
        else:  # If we can validate for p fully, this is the correct one
            return len(slots)
    return len(pattern)

def run_all(example_run: Union[int, bool]):

    data = ProcessInput(example_run=example_run, day=4, year=2026).data
    full_data = "".join(data)
    result_part1 = sum(find_len_shortest_sequence(row) for row in data)
    result_part2 = find_len_shortest_sequence(full_data)

    extra_out = {'Number of barcode snippets in input': len(data),
                 'Length of combined barcode': len(full_data),}

    return result_part1, result_part2, extra_out


if __name__ == "__main__":
    run_day(run_all, [1, 2])
