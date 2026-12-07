from functools import lru_cache
from typing import Union

import z3

from util.util import ProcessInput, run_day


def find_location_z3(loc_key, data):
    solver = z3.Solver()
    locations = {}

    def location(this_name):
        if this_name not in locations:
            index = len(locations)
            locations[this_name] = z3.Real(f"x_{index}"), z3.Real(f"y_{index}")
        return locations[this_name]

    for row in data:
        name, description = row.split(" is ", 1)
        x, y = location(name)  # Create variable for x and y of this location if not yet existing

        if description.startswith("at "):
            x_value, y_value = description.removeprefix("at ").split(",", 1)
            solver.add(x == int(x_value), y == int(y_value))
        elif description.startswith("between "):
            left, right = description.removeprefix("between ").split(" and ", 1)
            left_x, left_y = location(left)
            right_x, right_y = location(right)
            solver.add(2 * x == left_x + right_x)
            solver.add(2 * y == left_y + right_y)
        else:
            transformation, ref = description.rsplit(" from ", 1)
            x_offset, y_offset = (int(value) for value in transformation.split(",", 1))
            ref_x, ref_y = location(ref)
            solver.add(x == ref_x + x_offset)
            solver.add(y == ref_y + y_offset)

    # Check and solve model
    solver.check()
    model = solver.model()

    # Find solution from it
    x, y = locations[loc_key]
    point = tuple(model.eval(coordinate) for coordinate in (x, y))

    return point, len(locations)

def run_all(example_run: Union[int, bool]):

    data = ProcessInput(example_run=example_run, day=7, year=2026).data

    location_map = {}
    for row in data:
        key, val = row.split(' is ')
        location_map[key] = val

    @lru_cache
    def find_location(loc_key) -> tuple[int, int]:
        loc_val: str = location_map[loc_key]
        if loc_val.startswith('at'):
            return tuple([int(x) for x in loc_val.replace('at ', '').split(',', 1)])
        elif loc_val.startswith('between'):
            locs = loc_val.replace('between ', '').split(' and ')
            locs = find_location(locs[0]), find_location(locs[1])
            return (locs[0][0] + locs[1][0]) // 2, (locs[0][1] + locs[1][1]) // 2
        else:
            transformation, ref = loc_val.split(' from ')
            ref = find_location(ref)
            ops = transformation.split(',')
            x = ref[0] + int(ops[0][1:]) if ops[0][0] == '+' else ref[0] - int(ops[0][1:])
            y = ref[1] + int(ops[1][1:]) if ops[1][0] == '+' else ref[1] - int(ops[1][1:])
            return x, y

    result_part1 = find_location('SHOVEL')
    result_part2, nr_points = ('N/A', 8) if example_run else find_location_z3('X', data)

    extra_out = {'Number of rows in input': len(data),
                 'Number of points': nr_points}

    return result_part1, result_part2, extra_out


if __name__ == "__main__":
    run_day(run_all, [1])
