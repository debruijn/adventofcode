from typing import Union, cast
from util.util import ProcessInput, run_day
from intervalues import IntervalSet, BaseDiscreteInterval, combine_intervals_set_discrete


def process_instructions(data):
    instructions = []
    for row in data:
        if '- acc' in row:
            sub = True
        else:
            sub = False

        num = int(row.split(' ')[4 - 2*sub])
        ub, lb = None, None  # math.inf, -math.inf  does not work with part 2 and intervalues
        if '<' in row:
            ub = int(row.rsplit(' ',1)[1])
        if '>' in row:
            lb = int(row.rsplit(' ', 1)[1])
        instructions.append((sub, num, lb, ub))
    return instructions


def run_instructions(val, instructions):
    for instr in instructions:
        sub, num, lb, ub = instr
        if (
            (lb is None or val > lb)
            and (ub is None or val < ub)
        ):
            val = num - val if sub else num + val
        # When working with math.inf/-math.inf this becomes much cleaner:
        # val = num + (-1 * val if sub else val) if lb < val < ub else val
    return val


def inverted_instruction(intervals: IntervalSet, instruction) -> IntervalSet:
    sub, num, lb, ub = instruction
    previous_intervals = []

    def add_interval(low: int, high: int):
        # util function to add intervals to list
        if low <= high:
            previous_intervals.append(BaseDiscreteInterval(low, high))

    for interval in intervals:
        start = cast(int, interval.start)
        stop = cast(int, interval.stop)

        # Values outside the bounds can be reached by original values outside those bounds - add those as options
        if lb is not None:
            add_interval(start, min(stop, lb))
        if ub is not None:
            add_interval(max(start, ub), stop)

        # Then also check how the transformation would resolve, e.g. the overlap of our current interval after applying
        # reverse instruction and the bounds
        if sub:
            # y = num - x reverses interval endpoints when solved for x.
            transformed_low = num - stop
            transformed_high = num - start
        else:
            # y = num + x keeps endpoint order when solved for x.
            transformed_low = start - num
            transformed_high = stop - num

        if lb is not None:
            transformed_low = max(transformed_low, lb + 1)
        if ub is not None:
            transformed_high = min(transformed_high, ub - 1)
        add_interval(transformed_low, transformed_high)

    return combine_intervals_set_discrete(previous_intervals)


def run_inverted_instructions(val, instructions):
    possible_values = IntervalSet(BaseDiscreteInterval(val, val))
    for instruction in reversed(instructions):
        possible_values = inverted_instruction(possible_values, instruction)
    return possible_values


def run_all(example_run: Union[int, bool]):

    data = ProcessInput(example_run=example_run, day=11, year=2026).data

    instructions = process_instructions(data)
    result_part1 = run_instructions(2026, instructions)

    intervals = run_inverted_instructions(2026, instructions)
    result_part2 = sum([x.stop - x.start + 1 for x in intervals])

    extra_out = {
        'Number of instructions in input': len(instructions),
        'Number of intervals after reversing': len(intervals),
    }

    return result_part1, result_part2, extra_out


if __name__ == "__main__":
    run_day(run_all, [1])
