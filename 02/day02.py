from itertools import count

ORDER = 'roygbv'
ORDER2 = ORDER * 2

def steps(next: str, current: str) -> int:
    current_idx = ORDER2.index(current)
    next_idx = ORDER2.index(next, current_idx + 1)
    return (next_idx - current_idx)

def run(program: str) -> int:
    curr = 'r'
    s = 0
    for c in program:
        s += steps(c, curr)
        curr = c
    return s

def optimize(program: str) -> str:
    data = {
        a: program.count(a)
        for a in set(program)
    }
    out = ''
    current = 'r'
    while len(data) > 0:
        next_c = None
        max_s = 0
        for c in data.keys():
            new_s = steps(c, current)
            if new_s > max_s:
                next_c = c
                max_s = new_s
        if next_c is None:
            raise ValueError('No next character found')
        out += next_c * data[next_c]
        data.pop(next_c)
        current = next_c
    return out


assert steps('r', 'r') == len(ORDER)

assert run('obbvb') == 16
assert run('roygbv') == 11
assert run('vbgyor') == 30
assert run('vvvvvv') == 35

assert optimize('rybryb') == 'rrbbyy'
assert run(optimize('rybryb')) == 32
assert run(optimize('vrvbvg')) == 33
assert run(optimize('groovyyoyo')) == 55
assert run(optimize('roygbvroygbvroygbv')) == 103


def main():
    with open('input.txt') as f:
        program = f.readline().strip()
        print(run(program))
        print(run(optimize(program)))

if __name__ == '__main__':
    main()
