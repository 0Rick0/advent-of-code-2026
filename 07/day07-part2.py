import dataclasses
import re
from dataclasses import dataclass
from typing import LiteralString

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
class Constraint:
    position_type: LiteralString['exact'] | LiteralString['between'] | LiteralString['delta']
    x: int
    y: int
    label: str
    other1: str | None
    other2: str | None

    def nodes(self) -> list[str]:
        nodes = [self.label]
        if self.other1 is not None:
            nodes.append(self.other1)
        if self.other2 is not None:
            nodes.append(self.other2)
        return nodes

    @staticmethod
    def from_line(line: str) -> "Constraint":
        if match := RE_EXACT.match(line):
            return Constraint('exact', int(match.group('x')), int(match.group('y')), match.group('id'), None, None)
        elif match := RE_DELTA.match(line):
            return Constraint('delta', int(match.group('x')), int(match.group('y')), match.group('id'), match.group('other'), None)
        elif match := RE_BETWEEN.match(line):
            return Constraint('between', 0, 0,match.group('id'), match.group('other1'), match.group('other2'))
        else:
            raise ValueError(f"Invalid line format: {line}")

    def locate(self, current: str, nodes: dict[str, "Node"]) -> tuple[bool, int, int]:
        if self.position_type == 'exact' and current == self.label:
            return True, self.x, self.y
        elif self.position_type == 'delta' and current == self.label:
            # delta
            assert self.other1 is not None
            other = nodes[self.other1]
            if not other.located:
                return False, 0, 0
            return True, other.x + self.x, other.y + self.y
        elif self.position_type == 'delta' and current == self.other1:
            # reverse delta
            other = nodes[self.label]
            if not other.located:
                return False, 0, 0
            return True, other.x - self.x, other.y - self.y
        elif self.position_type == 'between' and current == self.label:
            # in between
            assert self.other1 is not None and self.other2 is not None
            other1 = nodes[self.other1]
            other2 = nodes[self.other2]
            if not other1.located or not other2.located:
                return False, 0, 0
            return True, (other1.x + other2.x) // 2, (other1.y + other2.y) // 2
        elif self.position_type == 'between' and current == self.other1:
            # to left of between
            a = nodes[self.label]
            b = nodes[self.other2]
            if not a.located or not b.located:
                return False, 0, 0
            dx = a.x - b.x
            dy = a.y - b.y
            return True, a.x - dx, a.y - dy
            # raise NotImplementedError('to left of between')
        elif self.position_type == 'between' and current == self.other2:
            # to left of between
            a = nodes[self.label]
            b = nodes[self.other1]
            if not a.located or not b.located:
                return False, 0, 0
            dx = a.x - b.x
            dy = a.y - b.y
            return True, a.x - dx, a.y - dy
            # raise NotImplementedError('to right of between')

        return False, 0, 0


@dataclass
class Node:
    label: str
    located: bool = False
    x: int = 0
    y: int = 0

    constraints: list[Constraint] = dataclasses.field(default_factory=list)



class Map:
    def __init__(self):
        self.nodes: dict[str, Node] = {}
        self.constraints: list[Constraint] = []

    def parse_input(self, data: str):
        for line in data.splitlines():
            constraint = Constraint.from_line(line)
            self.constraints.append(constraint)

            for node in constraint.nodes():
                if node not in self.nodes:
                    self.nodes[node] = Node(node)
                self.nodes[node].constraints.append(constraint)

    def all_located(self) -> bool:
        return all(node.located for node in self.nodes.values())

    def locate_nodes(self):
        no_located = 0
        for label, node in self.nodes.items():
            if node.located:
                continue
            for constraint in self.constraints:
                located, x, y = constraint.locate(label, self.nodes)
                if located:
                    no_located += 1
                    node.located = True
                    node.x = x
                    node.y = y
                    break
        print(no_located)


def test():
    test_map = Map()
    test_map.parse_input(SAMPLE_INPUT)
    # nodes = [Node.from_line(line) for line in SAMPLE_INPUT.splitlines()]
    # nodes_dict = {node.label: node for node in nodes}
    for i in range(100):
        test_map.locate_nodes()
        if test_map.all_located():
            print(f'Everything is located: {i}')
            break
    else:
        print('Not everything was located!')
    shovel = test_map.nodes['SHOVEL']
    assert shovel.located
    assert (shovel.x, shovel.y) == (10185, 13797)


def main():
    test()

    with open('input.txt', 'r') as f:
        real_map = Map()
        real_map.parse_input(f.read())
        # nodes = [Node.from_line(line) for line in f.readlines()]
        # nodes_dict = {node.label: node for node in nodes}
        for i in range(100):
            real_map.locate_nodes()
            if real_map.all_located():
                print(f'Everything is located: {i}')
                break
        else:
            print('Not everything was located!')
        shovel = real_map.nodes['SHOVEL']
        assert shovel.located
        print(shovel.x, shovel.y)

        X = real_map.nodes['X']
        assert X.located
        print(X.x, X.y)


if __name__ == '__main__':
    main()
