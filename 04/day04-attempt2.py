import itertools
from itertools import batched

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


assert pattern_matches('rg', 'r?rgr')

def calculate_pattern_size(pattern: str) -> int:
    stripped_pattern = pattern.lstrip('?')
    if len(stripped_pattern) == 0:
        return 1
    for pattern_part in range(1, len(stripped_pattern) + 1):
        parts = list(batched(stripped_pattern, pattern_part))
        for i in range(pattern_part):
            unique_chars = {s[i] if len(s) > i else '?' for s in parts}
            if len(unique_chars) != 1 and (len(unique_chars) != 2 or '?' not in unique_chars):
                break
        else: # no break
            return pattern_part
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
    assert calculate_pattern_size('rro???g?g?????r???????g???yy?v?o???vb?g???y??v?or????r?o????????r??v?r') == 16
    with open('input.txt') as f:
        pattern = ''.join(f.read().splitlines())
        print(calculate_pattern_size(pattern))


if __name__ == '__main__':
    main()
