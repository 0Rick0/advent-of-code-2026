from AStarSolver import AStarSolver, Maze, Cardinal

SINGLE_MAZE = ''']
#######
#@#...#
#.#.#.#
#...#.#
#.#####
#....S#
#######\
'''
SINGLE_MAZE_ANSWER = 'DDDDRRRR'
SAMPLE_MAZE = '''\
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################\
'''
SAMPLE_MAZE_ANSWERS = (
    'DDDDRRRR',
    'RRRRDDDD',
    'DDDDRRUURRDD',
)

FULL_SAMPLE = '''\
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################\
'''

CARD_CHAR = {
    Cardinal.EAST: 'R',
    Cardinal.WEST: 'L',
    Cardinal.NORTH: 'U',
    Cardinal.SOUTH: 'D',
}


def find_in_grid(grid: list[list[str]], char: str) -> tuple[int, int]:
    for y, row in enumerate(grid):
        for x, c in enumerate(row):
            if c == char:
                return x, y
    raise ValueError('Could not find char in grid')


def split_grid(grid: list[list[str]]) -> list[list[list[str]]]:
    # no bots
    bots = 0
    shelters = 0
    for row in grid:
        for cell in row:
            if cell == '@':
                bots += 1
            elif cell == 'S':
                shelters += 1
    assert bots == shelters

    grids = [[] for _ in range(bots)]
    row_length = len(grid[0])
    slices = splits(row_length, bots)
    for row in grid:
        for s, (start, end) in enumerate(slices):
            grids[s].append(row[start:end])

    for grid in grids:
        for row in grid:
            print(''.join(row))
    return grids


def splits(length: int, bots: int) -> list[tuple[int, int]]:
    # #@#...#@....#@....#
    # 0     6    12    18
    slices: list[tuple[int, int]] = []
    width = length // bots
    for i in range(bots):
        slices.append((i * width, (i + 1) * width + 1))
    return slices


def solve_maze(grid: list[list[str]]) -> str:
    start = find_in_grid(grid, '@')
    end = find_in_grid(grid, 'S')
    maze = Maze(grid, start, end)

    result = list(reversed(AStarSolver().solve_maze(maze)))
    path = []
    for a, b in zip(result, result[1:]):
        path.append(b.cardinal_relative_to(a))

    route = ''.join(CARD_CHAR[c] for c in path)
    return route


def test():
    grid = [[c for c in l] for l in SINGLE_MAZE.split('\n')]
    route = solve_maze(grid)
    assert len(route) == len(SINGLE_MAZE_ANSWER)
    assert route == SINGLE_MAZE_ANSWER

def calculate_moves(mazes: str) -> int:
    maze_blocks = mazes.split('\n\n')
    move_count = 1
    for maze_block in maze_blocks:
        grid = [[c for c in l] for l in maze_block.split('\n')]
        moves_in_grid = 0
        for sub_grid in split_grid(grid):
            route = solve_maze(sub_grid)
            moves_in_grid += len(route)
        move_count *= moves_in_grid
    return move_count


def main():
    test()

    sample_mazes = split_grid([[c for c in l] for l in SAMPLE_MAZE.split('\n')])
    for idx, sample_maze in enumerate(sample_mazes):
        solution = solve_maze(sample_maze)
        assert solution == SAMPLE_MAZE_ANSWERS[idx]

    assert calculate_moves(FULL_SAMPLE) == 48384

    with open('input.txt', 'r') as f:
        input_mazes = f.read()
        print(calculate_moves(input_mazes))


if __name__ == '__main__':
    main()
