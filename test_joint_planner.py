import unittest
from joint_planner import plan_joint
from path_verifier import verify
from warehouse_simulation import run
from robot_path_planner import coordinate


def layout(width,height,robots,walls=None):
    return {'width':width,'height':height,'walls':walls or [],'robots':[{'id':str(i),'start':a,'goal':b} for i,(a,b) in enumerate(robots)]}


class JointPlannerTests(unittest.TestCase):
    def test_swap_requires_detour(self):
        grid=layout(3,3,[([0,1],[2,1]),([2,1],[0,1])])
        result=plan_joint(grid,horizon=4)
        self.assertEqual(result['makespan'],4)
        self.assertFalse(verify(result['routes']))
        with self.assertRaisesRegex(ValueError,'No joint'):plan_joint(grid,horizon=3)
        report=run({'layout':grid,'planning_mode':'joint','horizon':4})
        self.assertTrue(report['engineering_analysis']['verified'])
        self.assertTrue(report['joint_search']['optimal_within_model'])

    def test_impossible_corridor_and_state_bound(self):
        grid=layout(2,1,[([0,0],[1,0]),([1,0],[0,0])])
        with self.assertRaisesRegex(ValueError,'No joint'):plan_joint(grid,horizon=10)
        with self.assertRaisesRegex(RuntimeError,'budget'):plan_joint(layout(3,3,[([0,0],[2,2])]),max_states=1)

    def test_validate_unique_goals_and_walls(self):
        with self.assertRaises(ValueError):plan_joint(layout(3,3,[([0,0],[2,2]),([1,1],[2,2])]))
        with self.assertRaises(ValueError):plan_joint(layout(3,3,[([0,0],[2,2])],[[2,2]]))

    def test_joint_search_improves_greedy_order(self):
        grid=layout(3,2,[([0,0],[1,1]),([1,0],[0,0])])
        prioritized=coordinate(grid,6)
        self.assertEqual(max(len(p)-1 for p in prioritized.values()),3)
        joint=plan_joint(grid,6)
        self.assertEqual(joint['makespan'],2)
        self.assertFalse(verify(joint['routes']))

    def test_verifier_rejects_teleport(self):
        grid=layout(3,3,[([0,0],[2,2])])
        self.assertTrue(any(c['kind']=='invalid_move' for c in verify({'0':[(0,0),(2,2)]},grid)))


if __name__=='__main__':unittest.main()
