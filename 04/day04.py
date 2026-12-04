import itertools

SAMPLES = [
    ('rgbrgbrgbr', 3),
    ('?rv', 2),
    ('o??v???y', 5),
    ('??bg?v??', 4),
    ('??b?????', 1),
    ('???', 1),
    ('v???', 1),
    ('???bbg', 3, 'bbg'),
    ('????r?o?', 3),
    ('o???b?g', 5),
    ('??oyo??v', 6),
    ('??b?g', 3),
    ('??v?gg??', 4),
    ('yrrorrrrrrrrrrrrrrrrrrrrrrrrrrrrr?', 33),
    ('rorov', 5),
    ('r?rg', 2),
    ('?g?rgy?g?rgb', 9),  # replaces the commented-out one
    ('r?rgr', 2),  # rg  -> rgrgr
    ('g?grg', 2),  # gr  -> grgrg
    ('o??g?', 2),  # og  -> ogogo
    ('r??gr', 2),  # rg  -> rgrgr
    ('b??y?', 2),  # by  -> bybyb
    ('r?g?r', 3),  # rxg -> r?g r? (x = any color)
    ('b?v?b', 3),  # bxv
    ('r?yrr', 3),  # rry -> rryrr
    ('r?brr', 3),  # rrb -> rrbrr
    # ('?g?rgy?g?rgb', 3)
]

CHARS = 'roygbv'

def pattern_matches(test_pattern: str, actual_pattern: str,  partial: bool=False) -> bool:
    _test_pattern = test_pattern
    while len(_test_pattern) < len(actual_pattern) and not partial:
        _test_pattern += test_pattern
    for a, b in zip(actual_pattern, _test_pattern):
        if a == '?':
            continue
        if a != b:
            return False
    return True

assert pattern_matches('r', 'rgbrgb') == False
assert pattern_matches('r', 'rgbrgb', partial=True) == True
assert pattern_matches('rg', 'rgbrgb', partial=True) == True
assert pattern_matches('rgr', 'rgbrgb', partial=True) == False

def find_shortest_repeating_pattern(pattern: str) -> str | None:
    pattern_length = len(pattern)
    for i in range(1, pattern_length):
        substr = pattern[:i]
        if '?' in substr:
            break
        if pattern_matches(substr, pattern):
            return substr
    return None

def find_random_pattern(target: str) -> str | None:
    total_length = len(target)
    for pattern_length in range(1, total_length + 1):
        for test_pattern in itertools.product(CHARS, repeat=pattern_length):
            test_pattern = ''.join(test_pattern)
            if pattern_matches(test_pattern, target):
                return ''.join(test_pattern)

def find_forward_pattern(current_pattern: str, target: str) -> str | None:
    if current_pattern and pattern_matches(current_pattern, target):
        return current_pattern
    if current_pattern and not pattern_matches(current_pattern, target, partial=True):
        return None

    next_chart = target[len(current_pattern)]
    if next_chart == '?':
        shortest_pattern = None
        for char in CHARS:
            found_pattern = find_forward_pattern(current_pattern + char, target)
            if found_pattern is not None:
                if not shortest_pattern or len(found_pattern) < len(shortest_pattern):
                    shortest_pattern = found_pattern
        return shortest_pattern
    else:
        return find_forward_pattern(current_pattern + next_chart, target)

assert pattern_matches('rg', 'r?rgr')
assert len(find_forward_pattern('', 'o??v???y')) == 5

def calculate_pattern_size(pattern: str) -> int:
    unique = set(c for c in pattern)
    if len(unique) == 1:
        return 1
    if len(unique) == 2 and '?' in unique:
        return 1
    stripped_wildcard = pattern.lstrip('?')
    shortest_pattern = find_shortest_repeating_pattern(stripped_wildcard)
    if shortest_pattern is not None:
        return len(shortest_pattern)

    forward_pattern = find_forward_pattern('', stripped_wildcard)
    if forward_pattern is not None:
        return len(forward_pattern)

    # best_pattern = find_random_pattern(stripped_wildcard)
    # if best_pattern is not None:
    #     return len(best_pattern)

    # return len(stripped_wildcard)

    raise ValueError(f'Unsupported pattern {pattern}')


def tests():
    for sample in SAMPLES:
        assert calculate_pattern_size(sample[0]) == sample[1], sample[0]


def main():
    tests()
    with open('input.txt') as f:
        total = 0
        for line in f:
            if not line:
                continue
            total += calculate_pattern_size(line.strip())
        print(total)


if __name__ == '__main__':
    main()
