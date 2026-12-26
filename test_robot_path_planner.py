from robot_path_planner import plan, coordinate
assert plan(3, 3, {(1, 0)}, (0, 0), (2, 0), set(), set()) is not None
config = {'width': 3, 'height': 3, 'walls': [], 'robots': [{'id': 'a', 'start': [0, 1], 'goal': [2, 1]}, {'id': 'b', 'start': [2, 1], 'goal': [0, 1]}]}
routes = coordinate(config)
a, b = (routes['a'], routes['b'])
for t in range(max(len(a), len(b))):
    x, y = (a[min(t, len(a) - 1)], b[min(t, len(b) - 1)])
    assert x != y
    if t > 0:
        assert (x, y) != (b[min(t - 1, len(b) - 1)], a[min(t - 1, len(a) - 1)])
print('Collision avoidance checks passed')
