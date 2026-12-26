"""Bounded optimal makespan search in joint robot configuration space."""
from collections import deque


def validate_layout(config):
    width,height=config['width'],config['height']
    if type(width) is not int or type(height) is not int or width<=0 or height<=0:
        raise ValueError('Invalid grid size')
    def point(value):
        if not isinstance(value,(list,tuple)) or len(value)!=2 or any(type(v) is not int for v in value):
            raise ValueError('Invalid coordinate')
        pos=tuple(value)
        if not (0<=pos[0]<width and 0<=pos[1]<height): raise ValueError('Coordinate outside grid')
        return pos
    walls={point(v) for v in config['walls']}
    names=[]; starts=[]; goals=[]
    for robot in config['robots']:
        name=robot['id']; start=point(robot['start']); goal=point(robot['goal'])
        if not isinstance(name,str) or not name or name in names or start in walls or goal in walls:
            raise ValueError('Duplicate ID or blocked endpoint')
        names.append(name); starts.append(start); goals.append(goal)
    if len(set(starts))!=len(starts) or len(set(goals))!=len(goals):
        raise ValueError('Shared start or goal')
    return width,height,walls,names,tuple(starts),tuple(goals)


def successors(state,neighbors):
    """Enumerate only collision-free simultaneous moves, pruning partial assignments."""
    partial=[]; occupied=set()
    def visit(i):
        if i==len(state):
            yield tuple(partial); return
        current=state[i]
        for nxt in neighbors[current]:
            if nxt in occupied: continue
            if any(nxt==state[j] and partial[j]==current and current!=nxt for j in range(i)): continue
            occupied.add(nxt); partial.append(nxt)
            yield from visit(i+1)
            partial.pop(); occupied.remove(nxt)
    yield from visit(0)


def plan_joint(config,horizon=60,max_states=20000):
    width,height,walls,names,start,target=validate_layout(config)
    if width*height>100 or len(names)>4:
        raise ValueError('Joint search supports at most 100 cells and four robots')
    if type(horizon) is not int or not 0<=horizon<=60 or type(max_states) is not int or not 1<=max_states<=50000:
        raise ValueError('Invalid joint search budget')
    valid={(x,y) for x in range(width) for y in range(height)}-walls
    neighbors={p:tuple(q for q in ((p[0]+1,p[1]),(p[0]-1,p[1]),(p[0],p[1]+1),(p[0],p[1]-1),p) if q in valid) for p in valid}
    queue=deque([(start,0)]); parent={start:None}
    while queue:
        state,depth=queue.popleft()
        if state==target:
            timeline=[]; current=state
            while current is not None:
                timeline.append(current); current=parent[current]
            timeline.reverse()
            paths={}
            for i,name in enumerate(names):
                path=[positions[i] for positions in timeline]
                # Keep the final stable arrival, not trailing stationary goal occupancy.
                while len(path)>1 and path[-2]==path[-1]: path.pop()
                paths[name]=path
            return {'routes':paths,'makespan':depth,'explored_states':len(parent),'optimal_within_model':True}
        if depth>=horizon: continue
        for nxt in successors(state,neighbors):
            if nxt in parent:continue
            if len(parent)>=max_states:raise RuntimeError('Joint search state budget exceeded')
            parent[nxt]=state; queue.append((nxt,depth+1))
    raise ValueError('No joint route within the configured horizon')
