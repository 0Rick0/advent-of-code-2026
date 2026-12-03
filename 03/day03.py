from dataclasses import dataclass
from typing import Generator

SAMPLES = [
    ('#...#\n'
     '.....\n'
     '.....\n'
     '.....\n'
     '#...#', 1),
    ('.#..#\n'
     '.....\n'
     '.....\n'
     '.#..#\n'
     '.....', 1),
    ('.....\n'
     '.....\n'
     '.##..\n'
     '.##..\n'
     '.....', 1),
    ('#.###\n'
     '.##.#\n'
     '##.##\n'
     '.#.#.\n'
     '.##.#', 1),
    ('#..#\n'
     '.##.\n'
     '.##.\n'
     '#..#', 2),
    ('#...#\n'
     '.....\n'
     '..#.#\n'
     '.....\n'
     '#.#.#', 2),
    ('#...#..\n'
     '.......\n'
     '..#...#\n'
     '.......\n'
     '#...#..\n'
     '.......\n'
     '..#...#', 2),
    ('.##..\n'
     '.##.#\n'
     '.....\n'
     '#.##.\n'
     '..##.', 2),
    ('#.#.#\n'
     '.....\n'
     '#.#.#\n'
     '.....\n'
     '#.#.#', 5),
    ('#####\n'
     '#####\n'
     '#####\n'
     '#####\n'
     '#####', 30),
]

SAMPLES_ROTATED = [
    ('#...#\n'
     '.....\n'
     '.....\n'
     '.....\n'
     '#...#', 1),
    ('.#...\n'
     '....#\n'
     '.....\n'
     '#....\n'
     '...#.', 1),
    ('..#..\n'
     '.....\n'
     '#...#\n'
     '.....\n'
     '..#..', 1),
    ('....#..\n'
     '.......\n'
     '#......\n'
     '.......\n'
     '......#\n'
     '.......\n'
     '..#....', 1),
    ('#..#..#\n'
     '.......\n'
     '.......\n'
     '#..#..#\n'
     '.......\n'
     '.......\n'
     '#..#..#', 6),
    ('..#....\n'
     '....#..\n'
     '.#....#\n'
     '...#...\n'
     '#....#.\n'
     '..#....\n'
     '....#..', 6),
    ('#.###\n'
     '.##.#\n'
     '##.##\n'
     '.#.#.\n'
     '.##.#', 5),
    ('#######\n'
     '#######\n'
     '#######\n'
     '#######\n'
     '#######\n'
     '#######\n'
     '#######', 196),
]


@dataclass
class Point:
    x: int
    y: int

    def delta(self, other) -> "Point":
        return Point(self.x - other.x, self.y - other.y)

    def rotate(self) -> "Point":
        return Point(-self.y, self.x)

    def offset(self, offset: "Point") -> "Point":
        return Point(self.x + offset.x, self.y + offset.y)

    def __hash__(self) -> int:
        return hash((self.x, self.y))


@dataclass
class Map:
    points: dict[Point, None]
    width: int
    height: int


def count_squares(map: Map) -> int:
    count = 0
    for point in map.points:
        # find point to right
        for next_x in range(point.x + 1, map.width):
            if Point(next_x, point.y) in map.points:
                # check if point is also in other cornors
                delta = next_x - point.x
                if Point(point.x, point.y + delta) in map.points \
                        and Point(next_x, point.y + delta) in map.points:
                    count += 1
    return count


def offsets(start: Point, map: Map) -> Generator["Point", None, None]:
    for y in range(start.y, map.height):
        for x in range(start.x + 1, map.width):
            if x == start.x and y == start.y:
                continue
            yield Point(x, y)


def count_squares_rotated(map: Map) -> int:
    count = 0
    for point in map.points:
        # find point to right
        for next_point in offsets(point, map):
            if next_point not in map.points:
                continue
            delta = next_point.delta(point)
            delta_2 = delta.rotate()
            delta_3 = delta_2.rotate()
            point_2 = next_point.offset(delta_2)
            point_3 = point_2.offset(delta_3)
            if point_2 in map.points and point_3 in map.points:
                count += 1
    return count


def parse_map(map: str) -> Map:
    points = dict()
    for y, line in enumerate(map.splitlines()):
        for x, c in enumerate(line):
            if c == '#':
                points[Point(x, y)] = None
    return Map(points, len(line), len(map.splitlines()))


def main():
    for sample in SAMPLES:
        map, expected = sample
        points = parse_map(map)
        actual = count_squares(points)
        assert actual == expected, f'Expected {expected}, but got {actual} for map \n{map}'

    with open('input.txt') as f:
        points = parse_map(f.read())
        actual = count_squares(points)
        print(actual)

    for sample_rotated, expected in SAMPLES_ROTATED:
        points = parse_map(sample_rotated)
        actual = count_squares_rotated(points)
        # expected = int(sample_rotated.splitlines()[-1])
        assert actual == expected, f'Expected {expected}, but got {actual} for map \n{sample_rotated}'

    with open('input.txt') as f:
        points = parse_map(f.read())
        actual = count_squares_rotated(points)
        print(actual)


if __name__ == '__main__':
    main()
