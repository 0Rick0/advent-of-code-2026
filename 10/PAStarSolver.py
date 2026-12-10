from collections import namedtuple
from math import hypot
from typing import Literal

Point = namedtuple('Point', ['x', 'y'])


def _dist_nodex(n1: Point, n2: Point):
    return hypot(n1.x - n2.x, n1.y - n2.y)


class PANode:
    robot_positions: list[Point]

    dist: float
    weight: int
    path: list[str]

    def __init__(self, robot_positions: list[Point], path: list[str], end_node: Point):
        self.robot_positions = robot_positions
        self.dist = sum(_dist_nodex(end_node, robot_pos) for robot_pos in robot_positions) / len(robot_positions)
        self.weight = len(path)//2  + 1  # TODO
        self.path = path

    def __lt__(self, other):
        return (self.dist + self.weight) < (other.dist + other.weight)

    def __repr__(self) -> str:
        return f"PANode({self.robot_positions}, {self.path}, {self.dist}, {self.weight})"

def move_point_in_direction(point: Point, direction: Literal["U", "D", "L", "R"]) -> Point:
    if direction == "U":
        return Point(point.x, point.y - 1)
    elif direction == "D":
        return Point(point.x, point.y + 1)
    elif direction == "L":
        return Point(point.x - 1, point.y)
    elif direction == "R":
        return Point(point.x + 1, point.y)
    else:
        raise ValueError("Invalid direction")


class PAStarSolver:
    grids: list[list[list[str]]]
    start: Point
    end: Point

    heads: list[PANode]
    visited: set[tuple[Point]]

    def __init__(self, grids: list[list[list[str]]], start: Point, end: Point):
        self.grids = grids
        self.heads = []
        self.visited = set()

        self.start = start
        self.end = end

        self.heads.append(PANode([start for _ in range(len(self.grids))], [], end))

    def move(self, node: PANode) -> list[PANode]:
        moves: list[PANode] = []
        for direction in ['U', 'D', 'L', 'R']:
            new_positions = []
            any_moved = False
            for idx, robot in enumerate(node.robot_positions):
                moved = move_point_in_direction(robot, direction)
                if self.grids[idx][moved.y][moved.x] in ['S', '.', '@']:
                    new_positions.append(moved)
                    any_moved = True
                else:
                    new_positions.append(robot)
            if any_moved:
                moves.append(PANode(new_positions, node.path + [direction], self.end))

        return moves

    def solve(self) -> list[str]:
        while True:
            self.heads.sort()
            head = self.heads.pop(0)

            if head.dist == 0:
                return head.path

            for move in self.move(head):
                if tuple(move.robot_positions) in self.visited:
                    continue
                self.visited.add(tuple(move.robot_positions))
                self.heads.append(move)

