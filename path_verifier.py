"""Independent space-time reservation verifier for coordinated robot paths."""

from robot_path_planner import coordinate

def verify(paths):
    occupied={}; edges={}
    conflicts=[]
    horizon=max(map(len,paths.values()),default=0)
    for tick in range(horizon):
        for robot,path in paths.items():
            if not path: continue
            pos=tuple(path[min(tick,len(path)-1)])
            key=(tick,pos)
            if key in occupied: conflicts.append({"time":tick,"robots":[occupied[key],robot],"kind":"vertex"})
            occupied[key]=robot
            if tick:
                prior=tuple(path[min(tick-1,len(path)-1)])
                opposing=(tick,pos,prior)
                if prior!=pos and opposing in edges: conflicts.append({"time":tick,"robots":[edges[opposing],robot],"kind":"swap"})
                edges[(tick,prior,pos)]=robot
    return conflicts

def analyze(data):
    paths=coordinate(data["layout"])
    conflicts=verify(paths)
    return {"robots":len(paths),"conflicts":conflicts,"verified":not conflicts,
            "reservation_count":sum(map(len,paths.values()))}
