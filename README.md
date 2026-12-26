# Warehouse Robot Path Planner

Multiple robots travelling on a shared grid need reservations in both space and time, not only individually short paths. This synthetic planner makes those reservations inspectable.

[![Tests](https://github.com/Ykpern/warehouse-robots/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/warehouse-robots/actions/workflows/tests.yml)

## Reserve time as well as position

The planner searches grid/time states with breadth-first search and accounts for previous routes' vertex and directed-edge reservations. The report calculates moves, waits and makespan. The independent verifier checks shared positions and opposite-direction edge swaps at each time step.

A spatial path alone cannot tell whether two robots collide. Store vertex and edge reservations by tick, then verify planned routes separately; sequential planning does not guarantee a solution exists for every layout.

### Space-time route planning and verification

The planning and verification stages separate reservation-aware route construction from independent checks for vertex conflicts and opposing edge swaps.

```mermaid
flowchart TD
    A["Grid layout, walls and robot endpoints"] --> B["Plan next robot using space-time BFS"]
    B --> C{"Collision-free path found?"}
    C -->|No| X["Raise no-path error"]
    C -->|Yes| D["Reserve path vertices and directed edges"]
    D --> E{"More robots?"}
    E -->|Yes| B
    E -->|No| F["Walk planned paths by time"]
    F --> G{"Two robots occupy same vertex?"}
    G -->|Yes| H["Record vertex conflict"]
    G -->|No| I["Inspect directed movement"]
    H --> I
    I --> J{"Opposing edge swap?"}
    J -->|Yes| K["Record swap conflict"]
    J -->|No| L["Continue reservation verification"]
    K --> L
    L --> M{"All time steps checked?"}
    M -->|No| F
    M -->|Yes| N["Return conflicts and verification status"]
```

### Source paths

| Module | Responsibility | Code entry points |
| --- | --- | --- |
| [`robot_path_planner.py`](robot_path_planner.py) | Plan space-time reserved paths | `plan`, `coordinate` |
| [`warehouse_simulation.py`](warehouse_simulation.py) | Conflict and makespan report (scenario orchestration) | `base_run`, `run` |
| [`path_verifier.py`](path_verifier.py) | Verify vertex and edge conflicts | `verify`, `analyze` |

## Joint-space search: find the minimum makespan on small grids

When prioritized planning fixes one robot's path first, that route can unnecessarily block another robot. [`joint_planner.py`](joint_planner.py) adds a bounded breadth-first search over tuples of all robot positions. Each expansion chooses simultaneous moves (including wait), rejecting shared destination vertices and opposing edge swaps while constructing the next tuple. A visited-state map prevents re-expanding the same configuration; parent links reconstruct individual routes.

```sh
python report_cli.py --input examples/joint-search.json
```

The [three-by-two fixture](examples/joint-search.json) assigns `a` from `(0,0)` to `(1,1)` and `b` from `(1,0)` to `(0,0)`. Prioritized planning takes three ticks. Joint planning finds a **two-tick** route: `a` moves via `(0,1)` and `b` directly into the vacated cell. The verified report explores 30 distinct configurations (discovered states), with no collisions. The search minimizes makespan in this discrete model because every simultaneous transition costs one tick.

The independent verifier also checks robot identity, endpoints, blocked cells and non-adjacent moves when given a layout. `planning_mode: "joint"` selects joint search; default `prioritized` keeps the larger-grid algorithm. Joint search is bounded to 100 grid cells, four robots, 60 ticks and a configurable state budget (20,000 default). Budget exhaustion is reported rather than presenting an unverified route as optimal.

## Two robots swap endpoints in a grid

Two virtual robots start at opposite ends of a three-by-three grid and request each other's destination. The plan finishes within four ticks, and the independent verifier confirms no same-cell or opposing-edge conflicts.

`layout` contains width, height, walls and robot objects with start and goal coordinates.

Input from [`examples/scenario.json`](examples/scenario.json):

```json
{
  "layout": {
    "width": 3,
    "height": 3,
    "walls": [],
    "robots": [
      {
        "id": "a",
        "start": [
          0,
          1
        ],
        "goal": [
          2,
          1
        ]
      },
      {
        "id": "b",
        "start": [
          2,
          1
        ],
        "goal": [
          0,
          1
        ]
      }
    ]
  }
}
```

| Measurement | Result | Report field |
| --- | --- | --- |
| Last arrival time in ticks | `4` | `makespan` |
| Core collision validation | `true` | `verified` |
| Independent reservation verification | `true` | `engineering_analysis.verified` |

## Reproduce the simulation

**Runtime:** Python 3.12; no external Python packages required.

```sh
git clone https://github.com/Ykpern/warehouse-robots.git
cd warehouse-robots
python report_cli.py --input examples/scenario.json --output report.json
```

The report prints UTF-8 JSON; `--output` also saves it.

## Explore a different input

Add an obstacle or switch two robots' start/goal positions; inspect planned waits and conflict checks.

## Model assumptions and limits

Prioritized planning may miss a solution even if another priority order works. The simulator has no physical robot dynamics, localization or safety certification.

Further work: Use scalable search, robot motion limits, richer scheduling and formal validation before deployment.

## Algorithm verification

Core checks: Obstacle-aware search, vertex collision prevention and head-on edge swap prevention.

[`test_path_verifier.py`](test_path_verifier.py) checks the sample invariants, including:

```python
self.assertTrue(report['verified'])
self.assertEqual(report['robots'], 2)
```

Commands in [GitHub Actions](.github/workflows/tests.yml):

```sh
python test_robot_path_planner.py
python test_warehouse_simulation.py
python test_server.py
python test_path_verifier.py
python test_client.py
python test_batch_runner.py
python test_joint_planner.py
```

<details>
<summary>Interactive replay — optional local interfaces</summary>

[`server.py`](server.py) and [`dashboard/`](dashboard/) provide the local editor:

```sh
python server.py --port 8000
```

Open <http://127.0.0.1:8000>; edit, run and export JSON.

In another terminal, run the [client](client.py) or [batch runner](batch_runner.py):

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
python batch_runner.py examples/batch.json --workers 2
```

- Read: `GET /api/info`, `GET /api/scenario`
- Execute: `POST /api/run`, `POST /api/batch` (body: `{"items": [...], "workers": 2}`). POST request bodies are limited to 256 KiB, with a five-second socket read timeout.
- Batch: ID + scenario per entry; 16 items, 4 workers maximum. Ordered results, isolated failures, successful-input SHA-256 fingerprints.

Raw HTTP request in PowerShell:

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

These interfaces bind to loopback for local experimentation.

</details>
