"""Provided checks for Lab 12."""
from copy import deepcopy
from math import inf


def check_dp(floyd_warshall, edit_distance):
    cases = []
    for name, weights, expected in [
        ('lecture graph', [[0,3,7,inf],[3,0,2,inf],[7,2,0,1],[inf,inf,1,0]],
         [[0,3,5,6],[3,0,2,3],[5,2,0,1],[6,3,1,0]]),
        ('empty graph', [], []),
        ('single vertex', [[0]], [[0]]),
        ('unreachable', [[0,2,inf],[inf,0,inf],[inf,inf,0]], [[0,2,inf],[inf,0,inf],[inf,inf,0]]),
        ('negative edge', [[0,4,8],[inf,0,-2],[inf,inf,0]], [[0,4,2],[inf,0,-2],[inf,inf,0]]),
        ('negative cycle', [[0,1,inf],[inf,0,-3],[1,inf,0]], None),
        ('disconnected negative cycle', [[0,inf,inf],[inf,0,-2],[inf,1,0]], None),
        ('zero cycle', [[0,0,5],[0,0,2],[inf,inf,0]], [[0,0,2],[0,0,2],[inf,inf,0]]),
        ('later intermediate', [[0,inf,inf,1],[inf,0,1,inf],[inf,inf,0,inf],[inf,1,inf,0]],
         [[0,2,3,1],[inf,0,1,inf],[inf,inf,0,inf],[inf,1,2,0]]),
    ]:
        cases.append(('Floyd: ' + name, floyd_warshall, (weights,), expected))
    for a, b, expected in [('', '', 0), ('', 'abc', 3), ('abc', '', 3),
                            ('cat', 'cut', 1), ('kitten', 'sitting', 3),
                            ('flaw', 'lawn', 2), ('same', 'same', 0),
                            ('ab', 'ba', 2), ('aaaa', 'aa', 2),
                            ('A', 'a', 1), ('abc', 'axbc', 1), ('abc', 'xyz', 3)]:
        cases.append((f'Edit: {a!r} to {b!r}', edit_distance, (a,b), expected))
    passed = unfinished = failed = 0
    for name, function, args, expected in cases:
        try:
            inputs = deepcopy(args)
            before = deepcopy(inputs)
            actual = function(*inputs)
            assert actual == expected, f'expected {expected!r}, got {actual!r}'
            assert inputs == before, 'input was modified'
        except NotImplementedError:
            unfinished += 1
            print(f'[TODO] {name}')
        except Exception as error:
            failed += 1
            print(f'[FAIL] {name}: {error}')
        else:
            passed += 1
            print(f'[PASS] {name}')
    print(f'{passed} passed; {unfinished} unfinished; {failed} failed')
    return int(passed != len(cases))
