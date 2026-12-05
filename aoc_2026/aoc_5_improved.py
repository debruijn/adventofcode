from typing import Union

from util.util import ProcessInput, run_day


_APPEND_DIGIT, _MULTIPLY, _DIVIDE, _REPLACE, _OCTAL, _BACKSPACE = range(6)


def parse_button(button):
    if button.isnumeric():
        return _APPEND_DIGIT, int(button)
    if button.startswith("*"):
        return _MULTIPLY, int(button[1:])
    if button.startswith("/"):
        return _DIVIDE, int(button[1:])
    if "->" in button:
        return _REPLACE, tuple(button.split("->"))
    if button == "oct":
        return _OCTAL, None
    if button == "bksp":
        return _BACKSPACE, None
    raise ValueError(f"Unknown button: {button}")


def press_button(number, button):
    operation, operand = button
    if operation == _APPEND_DIGIT:
        return number * 10 + operand
    if operation == _MULTIPLY:
        return number * operand
    if operation == _DIVIDE:
        return number // operand
    if operation == _REPLACE:
        old, new = operand
        return int(str(number).replace(old, new))
    if operation == _OCTAL:
        return int(oct(number).replace("0o", ""))
    if operation == _BACKSPACE:
        return number // 10
    raise ValueError(f"Unknown operation: {operation}")


def run_all(example_run: Union[int, bool]):
    data = ProcessInput(example_run=example_run, day=5, year=2026).data[0]
    button_labels = [button.strip("[]") for button in data.split("] [")]
    buttons = [parse_button(button) for button in button_labels]

    reachable_nums1 = set()
    current_nums = {0}
    for _ in range(3):
        current_nums = {
            press_button(number, button)
            for number in current_nums
            for button in buttons
        }
        reachable_nums1.update(current_nums)
    result_part1 = sum(reachable_nums1)

    reachable_nums2 = set()
    seen_nums = {0}
    next_nums = [0]
    while next_nums:
        number = next_nums.pop()
        for button in buttons:
            next_number = press_button(number, button)
            if next_number > 9999:
                continue
            reachable_nums2.add(next_number)
            if next_number not in seen_nums:
                seen_nums.add(next_number)
                next_nums.append(next_number)
    result_part2 = sum(reachable_nums2)

    extra_out = {
        "Number of different buttons in input": len(buttons),
        "Number of reachable numbers in part 1": len(reachable_nums1),
        "Number of reachable numbers in part 2": len(reachable_nums2),
    }
    return result_part1, result_part2, extra_out


if __name__ == "__main__":
    run_day(run_all, [1])
