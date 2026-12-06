import itertools
import re
from functools import cache
from itertools import chain, count

RE_BUTTON_LABEL = re.compile(r'\[([/*]?\d+|\d->\d|oct|bksp)]')


@cache
def action(label: str, display_current: int) -> int:
    if label == 'bksp':
        return display_current // 10
    elif label == 'oct':
        return int(oct(display_current)[2:], 10)
    elif label[0] == '/':
        divisor = int(label[1:])
        return display_current // divisor
    elif label[0] == '*':
        return display_current * int(label[1:])
    if label[1:3] == '->':
        old = label[0]
        new = label[3]
        return int(str(display_current).replace(old, new))
    else:
        return display_current * 10 + int(label)


class Button:
    def __init__(self, label: str):
        result = RE_BUTTON_LABEL.match(label)

        if not result:
            raise ValueError(f'Invalid button label: {label}')

        self.label = result.group(1)

    def __repr__(self) -> str:
        return f'[{self.label}]'

    def action(self, display_current: int) -> int:
        return action(self.label, display_current)


class FancyMicrowave:
    def __init__(self):
        self.display = 0

    def push_button(self, button: Button):
        new_value = button.action(self.display)
        if new_value >= 10000:
            return
        self.display = new_value


TEST_CASES = {
    "[9][oct][bksp]": 1,
    "[9][/2][/2]": 2,
    "[9][/2]": 4,
    "[9][oct][/2]": 5,
    "[9][*9][bksp]": 8,
    "[9]": 9,
    "[9][oct]": 11,
    "[9][oct][oct]": 13,
    "[9][/2][*9]": 36,
    "[9][*9][/2]": 40,
    "[9][9][/2]": 49,
    "[9][*9]": 81,
    "[9][*9][1->9]": 89,
    "[9][9]": 99,
    "[9][oct][9]": 119,
    "[9][*9][oct]": 121,
    "[9][9][oct]": 143,
    "[9][*9][*9]": 729,
    "[9][*9][9]": 819,
    "[9][9][*9]": 891,
    "[9][9][9]": 999,
}


def parse_buttons(button_labels: str) -> list[Button]:
    return [Button(label + ']') for label in button_labels.split(']') if label]


def all_unique_possible_combinations(buttons: list[Button], repeat: int) -> int:
    all_buttons = chain.from_iterable(map(lambda x: itertools.product(buttons, repeat=x), range(1, repeat + 1)))
    display_values: set[int] = set()
    for button_combination in all_buttons:
        presses = list(button_combination)
        microwave = FancyMicrowave()
        for button in presses:
            microwave.push_button(button)
        display_values.add(microwave.display)
    return sum(display_values)


def all_unique_possible_combinations3(buttons: list[Button]):
    to_check: list[tuple[int, Button]] = [(int(0), b) for b in buttons]
    checked: set[int] = {0}

    for i in count():
        if i % 10_000 == 0:
            print(f'{i}: {len(checked)} {len(to_check)}')
        try:
            display, button = to_check.pop()
        except IndexError:
            break
        result = action(button.label, display)
        if result > 9999:
            continue
        if result in checked:
            continue
        checked.add(result)
        for next_button in buttons:
            to_check.append((result, next_button))
    return sum(checked)


def test():
    for button_labels, expected in TEST_CASES.items():
        buttons = parse_buttons(button_labels)
        microwave = FancyMicrowave()
        for button in buttons:
            microwave.push_button(button)
        assert microwave.display == expected
    buttons = [Button(label) for label in '[9] [*9] [/2] [1->9] [oct] [bksp]'.split(' ')]
    assert all_unique_possible_combinations(buttons, repeat=3) == 4268
    results = all_unique_possible_combinations3(buttons)
    assert results == 35332647, f'{results}'


def main():
    test()

    with open('input.txt') as f:
        buttons = [Button(label) for label in f.readline().split(' ')]
        print(all_unique_possible_combinations(buttons, 3))

    with open('input.txt') as f:
        buttons = [Button(label) for label in f.readline().split(' ')]
        found = all_unique_possible_combinations3(buttons)
        print(found)


if __name__ == '__main__':
    main()
