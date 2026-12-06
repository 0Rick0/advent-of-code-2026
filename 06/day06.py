SAMPLE = '''\
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3'''
SAMPLE_EXPECTED = [
    [4, 9, 2],
    [1, 6, 5],
    [3, 8, 7],
]


def parse_input(input: str) -> dict[int, set[int]]:
    connections = {}
    for line in input.splitlines():
        start, connections_str = line.split('-')
        targets = list(map(int, connections_str.split(',')))
        start = int(start)
        if start not in connections:
            connections[start] = set()
        connections[start].update(targets)
        for target in targets:
            if target not in connections:
                connections[target] = set()
            connections[target].add(start)

    for _, val in connections.items():
        assert len(val) >= 2 or len(val) <= 4

    return connections


def build_grid(connections: dict[int, set[int]]) -> list[list[int]]:
    for start, direct in connections.items():
        if len(direct) == 2:
            break
    else:
        raise ValueError('No start found')

    print(f'starting at {start}')

    grid = [
        [start, direct.pop()],
        [direct.pop()]
    ]

    while True:
        # fill corners
        for i in range(1, len(grid[0])):
            p1 = (len(grid) - i, i - 1)
            p2 = (len(grid) - i - 1, i)
            p3 = (len(grid) - i - 1, i - 1)
            d = (len(grid) - i, i)

            n1 = grid[p1[0]][p1[1]]
            n2 = grid[p2[0]][p2[1]]
            n3 = grid[p3[0]][p3[1]]
            c1 = connections[n1] - {n3}
            c2 = connections[n2] - {n3}
            intersection = c1.intersection(c2)
            assert len(intersection) == 1
            grid[d[0]].insert(d[1], intersection.pop())
        # fill edges
        last_num = grid[0][-1]
        last_cons = connections[last_num]
        edges = last_cons - {grid[0][-2], grid[1][-1]}
        if len(edges) == 0:
            break
        assert len(edges) == 1
        grid[0].append(edges.pop())

        last_num = grid[-1][0]
        last_cons = connections[last_num]
        edges = last_cons - {grid[-1][1], grid[-2][0]}
        assert len(edges) == 1
        grid.append([edges.pop()])

    # fill in rest of square
    for i in range(1, len(grid)):
        while len(grid[i]) < len(grid[i - 1]):
            last_left = grid[i][-1]
            above = grid[i - 1][len(grid[i])]
            last_left_above = grid[i - 1][len(grid[i]) - 1]
            intersection = connections[last_left].intersection(connections[above]) - {last_left_above}
            assert len(intersection) == 1
            grid[i].insert(len(grid[i]), intersection.pop())
    return grid


def find_middle(grid: list[list[int]]) -> int:
    middle = len(grid) // 2
    return grid[middle][middle]


def find_in_grid(grid: list[list[int]], to_find: int) -> tuple[int, int]:
    for y in range(len(grid)):
        for x in range(len(grid[y])):
            if grid[y][x] == to_find:
                return x, y
    raise ValueError(f'Could not find {to_find} in grid')


def rotate_90(grid: list[list[int]]) -> list[list[int]]:
    new_grid = []
    for y in range(len(grid)):
        new_row = []
        for x in range(len(grid)):
            new_row.append(grid[len(grid) - x - 1][y])
        new_grid.append(new_row)
    return new_grid


def orient_grid(
        first_known: tuple[int, int, int],
        second_known: tuple[int, int, int],
        grid: list[list[int]],
        depth=4
) -> list[list[int]]:
    if depth == 0:
        return orient_grid(first_known, second_known, grid[::-1])
        raise ValueError('Could not orient grid')
    first_coord = find_in_grid(grid, first_known[0])
    second_coord = find_in_grid(grid, second_known[0])
    dx_real = second_coord[0] - first_coord[0]
    dy_real = second_coord[1] - first_coord[1]
    dx_translated = second_known[1] - first_known[1]
    dy_translated = second_known[2] - first_known[2]

    '''
    dx = dx and dy = dy
    001 001
    010 010
    000 000
    
    dx => dy and dy => -dx
    001 000
    010 010
    000 001
    
    dx => -dx and dy => -dy
    001 000
    010 010
    000 100
    
    dx = -dy and dy = -dx
    001 100
    010 010
    000 000
    '''

    if dx_real == dx_translated and dy_real == dy_translated:
        return grid
    else:
        return orient_grid(first_known, second_known, rotate_90(grid), depth=depth - 1)


def translate(
        grid: list[list[int]],
        first_val: int,
        first_known: tuple[int, int],
        second_val: int,
        second_known: tuple[int, int],
        unknown: int,
) -> tuple[int, int]:
    oriented_grid = orient_grid(
        (first_val, *first_known),
        (second_val, *second_known),
        grid,
    )
    first_oriented = find_in_grid(oriented_grid, first_val)
    unknown_oriented = find_in_grid(oriented_grid, unknown)
    dx_or = first_oriented[0] - unknown_oriented[0]
    dy_or = first_oriented[1] - unknown_oriented[1]
    return first_known[0] - dx_or, first_known[1] - dy_or


def test():
    assert rotate_90([
        [1, 2, 3],
        [4, 5, 6],
        [7, 8, 9],
    ]) == [
               [7, 4, 1],
               [8, 5, 2],
               [9, 6, 3],
           ]
    result = parse_input(SAMPLE)
    grid = build_grid(result)
    assert find_middle(grid) == 6

    found = translate(
        grid,
        1,
        (11, 20),
        2,
        (10, 22),
        7
    )
    assert found == (12, 22)


def main():
    test()

    with open('input.txt') as f:
        result = parse_input(f.read())
        grid = build_grid(result)
        print(find_middle(grid))

        print(translate(
            grid,
            1,
            (47, 30),
            2,
            (29, 59),
            2026
        ))


if __name__ == '__main__':
    main()
