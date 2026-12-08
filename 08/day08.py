from itertools import count


def extend_password(password: str, length: int):
    chars = password[length - 1: length - 1 + length]
    assert len(chars) == length
    return password + ''.join(chars[::-1])

assert extend_password('abcde', 1) == 'abcdea'
assert extend_password('abcdea', 2) == 'abcdeacb'

def extend_password_iterative(seed: str, start: int, length: int):
    current = seed
    for n in count(1):
        current = extend_password(current, n)
        if len(current) >= length + start:
            break
    return current

assert extend_password_iterative('abcde', 60, 11) == 'abcdeacbedccaedebcaecdebcaaccdebcdeaccdebbedeaccdeacbedeaccdceacbedeacc'

def compute_password(password: str, start: int, length: int):
    return extend_password_iterative(password, start, length)[start-1:start + length-1]

assert compute_password('abcde', 60, 8) == 'dceacbed'

def main():
    with open('input.txt') as f:
        label, seed = f.readline().strip().split(': ')
        assert label == 'Seed'
        label, start = f.readline().strip().split(': ')
        assert label == 'Password start'
        start = int(start)
        label, length = f.readline().strip().split(': ')
        assert label == 'Password length'
        length = int(length)
        print(compute_password(seed, start, length))

if __name__ == '__main__':
    main()