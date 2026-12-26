"""Coordinate time-reserved warehouse routes, verify all vertex and edge constraints, and calculate travel, wait and total makespan metrics."""
from robot_path_planner import coordinate
from joint_planner import plan_joint

def base_run(data):
    mode=data.get('planning_mode','prioritized')
    if mode=='joint':
        joint=plan_joint(data['layout'],data.get('horizon',60),data.get('max_states',20000))
        routes=joint['routes']
    elif mode=='prioritized':
        routes=coordinate(data['layout'],data.get('horizon',60))
        joint=None
    else: raise ValueError('Unknown planning mode')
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
    report={'routes': routes, 'metrics': metrics, 'makespan': max(0, horizon - 1), 'collisions': collisions, 'verified': not collisions}
    if joint is not None:
        report['joint_search']={k:v for k,v in joint.items() if k!='routes'}
    return report


from path_verifier import analyze as engineering_analysis

def run(data):
    """Execute core and independent engineering analyses on a shared scenario."""
    report = base_run(data)
    return {**report, "engineering_analysis": engineering_analysis(data, report['routes'])}
