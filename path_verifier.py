"""Independent space-time reservation verifier for coordinated robot paths."""

from robot_path_planner import coordinate

def verify(paths,layout=None):
    occupied={}; edges={}
    conflicts=[]
    if layout is not None:
        from joint_planner import validate_layout
        width,height,walls,names,starts,goals=validate_layout(layout)
        if set(paths)!=set(names): conflicts.append({'kind':'robot_set'})
        for name,start,goal in zip(names,starts,goals):
            path=paths.get(name,[])
            if not path or tuple(path[0])!=start or tuple(path[-1])!=goal:
                conflicts.append({'robot':name,'kind':'endpoint'});continue
            for tick,value in enumerate(path):
                pos=tuple(value)
                if len(pos)!=2 or not (0<=pos[0]<width and 0<=pos[1]<height) or pos in walls:
                    conflicts.append({'robot':name,'time':tick,'kind':'invalid_cell'})
                if tick and sum(abs(a-b) for a,b in zip(pos,path[tick-1]))>1:
                    conflicts.append({'robot':name,'time':tick,'kind':'invalid_move'})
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

def analyze(data,paths=None):
    if paths is None:
        if data.get('planning_mode')=='joint':
            from joint_planner import plan_joint
            paths=plan_joint(data['layout'],data.get('horizon',60),data.get('max_states',20000))['routes']
        else: paths=coordinate(data['layout'],data.get('horizon',60))
    conflicts=verify(paths,data['layout'])
    return {"robots":len(paths),"conflicts":conflicts,"verified":not conflicts,
            "reservation_count":sum(map(len,paths.values()))}
