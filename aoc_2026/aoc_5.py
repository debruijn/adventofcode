import itertools
from typing import Union
from util.util import ProcessInput, run_day


def press_btn(num, btn):
    if btn.isnumeric():
        num = num * 10 + int(btn)
    elif btn.startswith('*'):
        num *= int(btn[1:])
    elif btn.startswith('/'):
        num //= int(btn[1:])
    elif '->' in btn:
        a, b = btn.split('->')
        num = int(str(num).replace(a, b))
    elif btn == 'oct':
        num = int(oct(num).replace('0o', ''))
    elif btn == 'bksp':
        num //= 10
    else:
        print(f'btn should not exist: {btn}')
    return num


def press_n_buttons(n: int, buttons: list[str], opts: set):
    for combo in itertools.product(buttons, repeat=n):
        num = 0

        for btn in combo:
            num = press_btn(num, btn)

        opts.add(num)
    return opts

def run_all(example_run: Union[int, bool]):

    data = ProcessInput(example_run=example_run, day=5, year=2026).data[0]

    buttons = [x.replace('[', '').replace(']', '') for x in data.split('] [')]

    opts = press_n_buttons(3, buttons, set())
    opts = press_n_buttons(2, buttons, opts)
    opts = press_n_buttons(1, buttons, opts)

    result_part1 = sum(opts)

    possible_opts = set()
    next_opts = [(0, x) for x in buttons]
    while len(next_opts) > 0:

        num, btn = next_opts.pop()
        num = press_btn(num, btn)

        if num in possible_opts or num>9999:
            continue

        possible_opts.add(num)
        next_opts.extend([(num, x) for x in buttons])

    result_part2 = sum(possible_opts)

    extra_out = {'Number of rows in input': len(data)}  # TODO: create dict of additional things to have them printed

    return result_part1, result_part2, extra_out


if __name__ == "__main__":
    run_day(run_all, [1])
