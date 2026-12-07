import re
from dataclasses import dataclass
from typing import Literal, LiteralString

RE_EXACT = re.compile(r'(?P<id>[A-Z]+) is at (?P<x>\d+),(?P<y>\d+)')
RE_DELTA = re.compile(r'(?P<id>[A-Z]+) is (?P<x>[+-]\d+),(?P<y>[+-]\d+) from (?P<other>[A-Z]+)')
RE_BETWEEN = re.compile(r'(?P<id>[A-Z]+) is between (?P<other1>[A-Z]+) and (?P<other2>[A-Z]+)')

SAMPLE_INPUT = '''\
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B\
'''

@dataclass
class Position:
    position_type: LiteralString['exact'] | LiteralString['between'] | LiteralString['delta']
    x: int
    y: int
    other1: str | None
    other2: str | None

    @staticmethod
    def from_line(line: str) -> tuple[str, "Position"]:
        if match := RE_EXACT.match(line):
            return match.group('id'), Position('exact', int(match.group('x')), int(match.group('y')), None, None)
        elif match := RE_DELTA.match(line):
            return match.group('id'), Position('delta', int(match.group('x')), int(match.group('y')), match.group('other'), None)
        elif match := RE_BETWEEN.match(line):
            return match.group('id'), Position('between', 0, 0, match.group('other1'), match.group('other2'))
        else:
            raise ValueError(f"Invalid line format: {line}")

@dataclass
class Node:
    label: str

    position: Position

    @staticmethod
    def from_line(line: str) -> Node:
        label, position = Position.from_line(line)
        return Node(label, position)

def get_coords(node: str, nodes: dict[str, Node]) -> tuple[int, int]:
    node = nodes[node]
    if node.position.position_type == 'exact':
        return node.position.x, node.position.y
    elif node.position.position_type == 'delta':
        other_x, other_y = get_coords(node.position.other1, nodes)
        return other_x + node.position.x, other_y + node.position.y
    elif node.position.position_type == 'between':
        other1_x, other1_y = get_coords(node.position.other1, nodes)
        other2_x, other2_y = get_coords(node.position.other2, nodes)
        return (other1_x + other2_x)//2, (other1_y + other2_y)//2
    else:
        raise ValueError('Unsupported position type')


def test():
    nodes = [Node.from_line(line) for line in SAMPLE_INPUT.splitlines()]
    nodes_dict = {node.label: node for node in nodes}
    assert get_coords('SHOVEL', nodes_dict) == (10185,13797)


def main():
    test()

    with open('input.txt', 'r') as f:
        nodes = [Node.from_line(line) for line in f.readlines()]
        nodes_dict = {node.label: node for node in nodes}
        print(get_coords('SHOVEL', nodes_dict))
        # print(get_coords('X', nodes_dict))


if __name__ == '__main__':
    main()
