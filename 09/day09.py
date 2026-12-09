from enum import Enum


class Neighbour(Enum):
    UP = 0
    DOWN = 1
    LEFT = 2
    RIGHT = 3


BASE_PRINT_TIME = {
    '|': 2,
    '-': 3,
    'F': 5,
    '7': 7,
    'L': 11,
    'J': 13,
}


class Pcb:
    grid: list[list[str]]

    def __init__(self, grid: str):
        self.grid = []
        for line in grid.splitlines():
            self.grid.append([char for char in line])

    def deduce_corner(self, x: int, y: int) -> str | None:
        if x == 0 and y == 0:
            return 'F'
        elif x == 0 and y == len(self.grid) - 1:
            return 'L'
        elif x == len(self.grid[y]) - 1 and y == 0:
            return '7'
        elif x == len(self.grid[y]) - 1 and y == len(self.grid) - 1:
            return 'J'
        return None

    def two_neighbours(self, neighbours: set[Neighbour]) -> str| None:
        if neighbours == {Neighbour.UP, Neighbour.DOWN}:
            return  '|'
        elif neighbours == {Neighbour.LEFT, Neighbour.RIGHT}:
            return '-'
        elif neighbours == {Neighbour.LEFT, Neighbour.UP}:
            return 'J'
        elif neighbours == {Neighbour.LEFT, Neighbour.DOWN}:
            return '7'
        elif neighbours == {Neighbour.RIGHT, Neighbour.UP}:
            return 'L'
        elif neighbours == {Neighbour.RIGHT, Neighbour.DOWN}:
            return 'F'
        return None

    def deduce_traces(self) -> int:
        deduced = 0
        for y in range(len(self.grid)):
            for x in range(len(self.grid[y])):
                current = self.grid[y][x]
                if current != '.':
                    continue

                # corners
                corner = self.deduce_corner(x, y)
                if corner is not None:
                    self.grid[y][x] = corner
                    deduced += 1
                    continue

                neighbours = self.valid_neighbours(x, y)
                if len(neighbours) == 2:
                    new_value = self.two_neighbours(neighbours)
                    if new_value is not None:
                        self.grid[y][x] = new_value
                        deduced += 1
                        continue

                neighbours_no_dot = self.valid_neighbours(x, y, with_dot=False)
                if len(neighbours_no_dot) == 2:
                    new_value = self.two_neighbours(neighbours_no_dot)
                    if new_value is not None:
                        self.grid[y][x] = new_value
                        deduced += 1
                        continue

        return deduced

    def valid_neighbours(self, x: int, y: int, with_dot: bool = True) -> set[Neighbour]:
        neighbours = set()
        if x > 0:
            left = self.grid[y][x-1]
            if left in (['.', 'F', 'L', '-'] if with_dot else ['F', 'L', '-']):
                neighbours.add(Neighbour.LEFT)
        if x < len(self.grid[y]) - 1:
            right = self.grid[y][x+1]
            if right in (['.', '7', 'J', '-'] if with_dot else ['7', 'J', '-']):
                neighbours.add(Neighbour.RIGHT)
        if y > 0:
            above = self.grid[y-1][x]
            if above in (['.', 'F', '7', '|'] if with_dot else ['F', '7', '|']):
                neighbours.add(Neighbour.UP)
        if y < len(self.grid) - 1:
            below = self.grid[y+1][x]
            if below in (['.', 'L', 'J', '|'] if with_dot else ['L', 'J', '|']):
                neighbours.add(Neighbour.DOWN)
        return neighbours

    def deduce_all(self):
        while self.deduce_traces() > 0:
            pass

    def wall_hug(self):
        # keep going left from current position
        pass

    @property
    def combine_grid(self) -> str:
        return '\n'.join(''.join(line) for line in self.grid)

    @property
    def solved(self) -> bool:
        return all(c != '.' for line in self.grid for c in line)

    @property
    def print_time(self) -> int:
        total_print_time = 0
        for y in range(len(self.grid)):
            for x in range(len(self.grid[y])):
                c = self.grid[y][x]
                if c in ['#', '.']:
                    continue
                base_print_time = BASE_PRINT_TIME[c]
                position_factor = 1 + y + 1000 * x
                print_time = base_print_time * position_factor
                # print(f'{x=}, {y=}, {c=}, {position_factor=}, {print_time=} {total_print_time+print_time=}')
                total_print_time += print_time
        return total_print_time


def build_pcb(grid: str) -> Pcb:
    pcb = Pcb(grid)
    pcb.deduce_all()
    return pcb


def test():
    tiny_pcb = Pcb('''\
F-7
|#|
L-J\
''')
    assert tiny_pcb.print_time == 50104, tiny_pcb.print_time
    pcb1 = build_pcb('''\
...#..
......
F...F.
L..7..
......
...#..''')
    print(pcb1.combine_grid)
    assert pcb1.combine_grid == '''\
F-7#F7
L.....
F..JF.
L..7..
F.....
L-J#LJ\
'''
    assert pcb1.print_time == 290521

    pcb2 = build_pcb('''\
..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........\
''')
    assert pcb2.combine_grid == '''\
F7F-.....7
|||F..|L..
..||FJL-..
...LJF-..J
L..7#L..-7
F..JF-.F7|
|F7#L..|||
|||F...JLJ
||||..---7
LJLJL----J\
'''
    assert pcb2.print_time == 1853455


def main():
    test()

    with open('input.txt') as f:
        pcb = build_pcb(f.read())
        print(pcb.combine_grid)
        print(pcb.print_time)


if __name__ == '__main__':
    main()
