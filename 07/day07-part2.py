import dataclasses
import re
from dataclasses import dataclass
from textwrap import indent
from typing import Literal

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
    position_type: Literal['exact', 'between', 'delta']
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

    def __hash__(self) -> int:
        return hash((self.position_type, self.x, self.y, self.label, self.other1, self.other2))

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

    def dumps(self) -> str:
        return f'{self.position_type} {self.label} {self.other1} {self.other2} {self.x} {self.y}'

    def other_node(self, label: str):
        for node in self.nodes():
            if node !=label:
                return node
        return None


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

    def extended_equal_between_constraints(self):
        # between
        duplicate_constraints = {}
        for constraint in self.constraints:
            if constraint.position_type != 'between':
                continue
            key = ''.join(sorted([constraint.other1, constraint.other2]))
            if key in duplicate_constraints:
                duplicate_constraints[key].append(constraint)
            else:
                duplicate_constraints[key] = [constraint]
        for key, constraints in duplicate_constraints.items():
            if len(constraints) > 1:
                print(f'Duplicate constraints for {key}: {constraints}')
            for constraint1 in constraints:
                for constraint2 in constraints:
                    if constraint1 == constraint2:
                        continue
                    # Inverse will be added later
                    print(f' Adding constraint {constraint1.label} -> {constraint2.label}')
                    self.add_delta(constraint1.label, constraint2.label)

        # right
        duplicate_constraints = {}
        for constraint in self.constraints:
            if constraint.position_type != 'between':
                continue
            key = ''.join(sorted([constraint.label, constraint.other1]))
            if key in duplicate_constraints:
                duplicate_constraints[key].append(constraint)
            else:
                duplicate_constraints[key] = [constraint]
        for key, constraints in duplicate_constraints.items():
            if len(constraints) > 1:
                print(f'Duplicate constraints for {key}: {constraints}')
            for constraint1 in constraints:
                for constraint2 in constraints:
                    if constraint1 == constraint2:
                        continue
                    # Inverse will be added later
                    print(f' Adding constraint {constraint1.other2} -> {constraint2.other2}')
                    self.add_delta(constraint1.other2, constraint2.other2)

        # left
        duplicate_constraints = {}
        for constraint in self.constraints:
            if constraint.position_type != 'between':
                continue
            key = ''.join(sorted([constraint.label, constraint.other2]))
            if key in duplicate_constraints:
                duplicate_constraints[key].append(constraint)
            else:
                duplicate_constraints[key] = [constraint]
        for key, constraints in duplicate_constraints.items():
            if len(constraints) > 1:
                print(f'Duplicate constraints for {key}: {constraints}')
            for constraint1 in constraints:
                for constraint2 in constraints:
                    if constraint1 == constraint2:
                        continue
                    # Inverse will be added later
                    print(f' Adding constraint {constraint1.other1} -> {constraint2.other1}')
                    self.add_delta(constraint1.other1, constraint2.other1)

    def extended_box_constraints(self):
        for node in self.nodes.values():
            betweens = []
            for constraint in self.constraints:
                if constraint.position_type == 'between' and constraint.label == node.label:
                    betweens.append(constraint)
            if len(betweens) == 0:
                continue
            for between in betweens:
                left = self.nodes[between.other1]
                right = self.nodes[between.other2]

                deltas_left = [c.other_node(left.label) for c in left.constraints if c.position_type == 'delta']
                deltas_right = [c.other_node(right.label) for c in right.constraints if c.position_type == 'delta']
                if len(deltas_left) == 0 or len(deltas_right) == 0:
                    continue

                for df in deltas_left:
                    dfn = self.nodes[df]
                    for dfnc in dfn.constraints:
                        if dfnc.position_type != 'between':
                            continue
                        for dr in deltas_right:
                            if dr in dfnc.nodes():
                                dc = [c for c in left.constraints if c.position_type == 'delta' and df in c.nodes()]
                                assert len(dc) == 1, f"Expected 1 delta constraint, got {len(dc)}"
                                dc = dc[0]
                                if dc.label == left.label:
                                    self.add_delta(node.label, dfnc.label, dc.x, dc.y, True)
                                else:
                                    self.add_delta(dfnc.label, node.label, dc.x, dc.y, True)

    def add_delta(self, label1: str, label2: str, x: int = 0, y: int = 0, apply_node=False):
        c = Constraint(
            'delta',
            x,
            y,
            label1,
            label2,
            None,
        )
        self.constraints.append(c)
        if apply_node:
            self.nodes[label1].constraints.append(c)
            self.nodes[label2].constraints.append(c)

    def apply_constraints(self):
        self.nodes = {}
        for constraint in self.constraints:
            for node in constraint.nodes():
                if node not in self.nodes:
                    self.nodes[node] = Node(node)
                self.nodes[node].constraints.append(constraint)

    def all_located(self) -> bool:
        return all(node.located for node in self.nodes.values())

    def locate_nodes(self) -> int:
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
        return no_located

    def dump_to_file(self, filename: str):
        with open(filename, 'w') as f:
            for label, node in self.nodes.items():
                f.write(f'{label}: {node.x}, {node.y} {'located' if node.located else 'not located'}\n')
                for constraint in node.constraints:
                    f.write(f'\t{constraint.dumps()}\n')

    def dump_locate(self, node: str, above: set[Constraint] | None=None) -> str:
        if above is None:
            above = set()
        if len(above) > 50:
            return '[TOO DEEP]\n'
        result = ''
        node = self.nodes[node]
        result += f'node: {node.label}\n'
        if node.located:
            result += f'\tlocated at {node.x}, {node.y}\n'
            return result
        for constraint in node.constraints:
            result += f'\t{constraint.dumps()}\n'
            if constraint in above:
                continue
            for other in constraint.nodes():
                if other == node.label:
                    continue
                result += indent(self.dump_locate(other, above | {constraint}), '\t\t')
        return result


def test():
    test_map = build_map(SAMPLE_INPUT)
    shovel = test_map.nodes['SHOVEL']
    assert shovel.located
    assert (shovel.x, shovel.y) == (10185, 13797)


def main():
    test()

    with open('input.txt', 'r') as f:
        real_map = build_map(f.read())
        shovel = real_map.nodes['SHOVEL']
        assert shovel.located
        print(shovel.x, shovel.y)

        X = real_map.nodes['X']
        # print(real_map.dump_locate('X'))
        real_map.dump_to_file('dump.txt')
        assert X.located
        print(X.x, X.y)


def build_map(inp: str) -> Map:
    real_map = Map()
    real_map.parse_input(inp)
    real_map.extended_equal_between_constraints()

    real_map.apply_constraints()
    real_map.extended_box_constraints()
    # nodes = [Node.from_line(line) for line in f.readlines()]
    # nodes_dict = {node.label: node for node in nodes}
    for i in range(100):
        no_located = real_map.locate_nodes()
        print(f'Located {no_located} nodes')
        if real_map.all_located() or no_located == 0:
            print(f'Finished locating, all located: {real_map.all_located()}, last located: {no_located}')
            print(len([node for node in real_map.nodes.values() if node.located]))
            break
    else:
        print('Not everything was located!')
    return real_map


if __name__ == '__main__':
    main()
