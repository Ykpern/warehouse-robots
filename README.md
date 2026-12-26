# Warehouse Robot Path Planner

[![Tests](https://github.com/Ykpern/warehouse-robots/actions/workflows/tests.yml/badge.svg)](https://github.com/Ykpern/warehouse-robots/actions/workflows/tests.yml)

Multiple robots travelling on a shared grid need reservations in both space and time, not only individually short paths. This synthetic planner makes those reservations inspectable.

## How it works

The planner searches grid/time states with breadth-first search and accounts for previous routes' vertex and directed-edge reservations. The report calculates moves, waits and makespan. The independent verifier checks shared positions and opposite-direction edge swaps at each time step.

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

## Getting started

**Requirements:** Python 3.12 (CI version). The repository has no third-party package installation step.

```sh
git clone https://github.com/Ykpern/warehouse-robots.git
cd warehouse-robots
```

Run the complete example without starting a server:

```sh
python report_cli.py --input examples/scenario.json --output report.json
```

For the interactive workbench, start the local service:

```sh
python server.py --port 8000
```

Visit <http://127.0.0.1:8000>. The page loads a sample scenario, lets you edit its JSON, sends it to the local workflow and displays the returned report. Use the export feature to save a JSON result.

## Input and sample results

`layout` contains width, height, walls and robot objects with start and goal coordinates.

| Field | Shape in the fixture |
| --- | --- |
| `layout` | object (4 keys) |

The shipped input in `examples/scenario.json` is reproduced below.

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

### What to look for in the report

The values below come from an actual local run of the shipped fixture. Arrays and long objects are summarized where necessary; the full command output contains every field. Timings, random IDs or platform-dependent measurements can vary.

| Result field | Meaning | Sample result |
| --- | --- | --- |
| `makespan` | Last arrival time in ticks | `4` |
| `verified` | Core collision validation | `true` |
| `engineering_analysis.verified` | Independent reservation verification | `true` |

The `engineering_analysis` section comes from `path_verifier.py`. It uses the assumptions described in the implementation notes above.

### Experiment

Add an obstacle or switch two robots' start/goal positions; inspect planned waits and conflict checks.

## Repository map

| File or directory | Responsibility |
| --- | --- |
| [`robot_path_planner.py`](robot_path_planner.py) | Plan space-time reserved paths. |
| [`warehouse_simulation.py`](warehouse_simulation.py) | Parse the current scenario and assemble the primary and independent reports. |
| [`path_verifier.py`](path_verifier.py) | Verify vertex and edge conflicts. |
| [`examples/scenario.json`](examples/scenario.json) | Reproducible input used by the report and tests. |
| `report_cli.py` | Offline JSON entry point, validation and optional atomic report output. |
| `server.py` | Loopback HTTP API and static workbench assets. |
| `client.py` | Local HTTP client with JSON responses and structured errors. |
| `batch_runner.py` / `examples/batch.json` | Bounded concurrent execution and its runnable input. |
| `dashboard/` | HTML, CSS and JavaScript for the scenario editor and report view. |
| `test_*` | Standalone core tests plus scenario, analysis and integration verification. |
| `.github/workflows/tests.yml` | CI commands for the repository. |

## Local API and batch execution

The service listens on loopback; it is for development rather than public deployment. While the server is running, the Python client can execute the same scenario through HTTP:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

| Method | Endpoint | Behavior |
| --- | --- | --- |
| `GET` | `/api/info` | Project title and request-size metadata. |
| `GET` | `/api/scenario` | Complete sample scenario. |
| `POST` | `/api/run` | Accept one JSON scenario and return its report. |
| `POST` | `/api/batch` | Accept `{ "items": [...], "workers": 2 }` and return ordered per-scenario results. |

Example of an equivalent request in PowerShell (with the server running):

```powershell
curl.exe -s -H "Content-Type: application/json" --data-binary "@examples/scenario.json" http://127.0.0.1:8000/api/run
```

Run several scenarios locally without HTTP:

```sh
python batch_runner.py examples/batch.json --workers 2
```

Each batch entry includes a unique ID and a scenario object. The batch runner accepts up to sixteen scenarios and four workers, preserves input order, isolates invalid entries and includes a SHA-256 fingerprint of each successful input. No report is written unless an output path is explicitly requested.

## Tests

Core checks: Obstacle-aware search, vertex collision prevention and head-on edge swap prevention.

The scenario and `path_verifier.py` tests check sample-specific behavior, the merged report and preservation of the input. Server and client tests make real loopback HTTP requests; the batch tests cover bounded execution, order and failure isolation.

A regression check from [`test_path_verifier.py`](test_path_verifier.py) pins the following sample expectations (excerpt):

```python
self.assertTrue(report['verified'])
self.assertEqual(report['robots'], 2)
```

Run the same standalone test scripts configured in GitHub Actions:

```sh
python test_robot_path_planner.py
python test_warehouse_simulation.py
python test_server.py
python test_path_verifier.py
python test_client.py
python test_batch_runner.py
```

## Scope and trade-offs

Prioritized planning may miss a solution even if another priority order works. The simulator has no physical robot dynamics, localization or safety certification.

A natural next step would be to use scalable search, robot motion limits, richer scheduling and formal validation before deployment.
