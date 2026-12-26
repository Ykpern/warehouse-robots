"""Coordinate time-reserved warehouse routes, verify all vertex and edge constraints, and calculate travel, wait and total makespan metrics."""
from app import coordinate

def run(data):
    routes = coordinate(data['layout'], data.get('horizon', 60))
    names = list(routes)
    horizon = max(map(len, routes.values()), default=0)
    collisions = []
    for t in range(horizon):
        for i, a in enumerate(names):
            for b in names[i + 1:]:
                pa = routes[a][min(t, len(routes[a]) - 1)]
                pb = routes[b][min(t, len(routes[b]) - 1)]
                if pa == pb:
                    collisions.append({'time': t, 'robots': [a, b], 'type': 'vertex'})
                if t and pa == routes[b][min(t - 1, len(routes[b]) - 1)] and (pb == routes[a][min(t - 1, len(routes[a]) - 1)]):
                    collisions.append({'time': t, 'robots': [a, b], 'type': 'edge'})
    metrics = {n: {'moves': sum((a != b for a, b in zip(p, p[1:]))), 'waits': sum((a == b for a, b in zip(p, p[1:]))), 'arrival': len(p) - 1} for n, p in routes.items()}
    return {'routes': routes, 'metrics': metrics, 'makespan': max(0, horizon - 1), 'collisions': collisions, 'verified': not collisions}
