import argparse
import json
from collections import deque
from pathlib import Path
from joint_planner import validate_layout

def plan(width, height, walls, start, goal, vertices, edges, horizon=60):
    if start in walls or goal in walls or start not in [(x, y) for x in range(width) for y in range(height)] or (not (0 <= goal[0] < width and 0 <= goal[1] < height)):
        raise ValueError('Invalid start or goal')
    if (start, 0) in vertices:
        return None
    initial = (start, 0)
    q = deque([initial])
    parent = {initial: None}
    while q:
        pos, t = q.popleft()
        if pos == goal and all(((goal, time) not in vertices for time in range(t, horizon + 1))):
            path = []
            state = (pos, t)
            while state is not None:
                path.append(state[0])
                state = parent[state]
            return path[::-1]
        if t >= horizon:
            continue
        for dx, dy in [(1, 0), (-1, 0), (0, 1), (0, -1), (0, 0)]:
            nxt = (pos[0] + dx, pos[1] + dy)
            state = (nxt, t + 1)
            if not (0 <= nxt[0] < width and 0 <= nxt[1] < height) or nxt in walls or state in vertices or ((nxt, pos, t) in edges) or (state in parent):
                continue
            parent[state] = (pos, t)
            q.append(state)
    return None

def coordinate(config, horizon=60):
    validate_layout(config)
    if type(horizon) is not int or horizon<0 or horizon>1000:
        raise ValueError('Invalid planning horizon')
    walls = {tuple(v) for v in config['walls']}
    vertices = set()
    edges = set()
    routes = {}
    for robot in config['robots']:
        path = plan(config['width'], config['height'], walls, tuple(robot['start']), tuple(robot['goal']), vertices, edges, horizon)
        if path is None:
            raise ValueError('No path for ' + robot['id'])
        routes[robot['id']] = path
        vertices.update(((pos, t) for t, pos in enumerate(path)))
        vertices.update(((path[-1], t) for t in range(len(path), horizon + 1)))
        edges.update(((a, b, t) for t, (a, b) in enumerate(zip(path, path[1:]))))
    return routes
if __name__ == '__main__':
    p = argparse.ArgumentParser()
    p.add_argument('config', type=Path)
    a = p.parse_args()
    print(json.dumps(coordinate(json.loads(a.config.read_text())), indent=2))
