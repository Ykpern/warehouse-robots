# Warehouse Robot Path Planner

Grid-based robot routing using breadth-first search with static obstacles and time reservations. Sequential priority planning prevents vertex collisions and head-on edge swaps in supported scenarios. No physical robots required.

## Run

```sh
python robot_path_planner.py warehouse.json
```

## Test

```sh
python test_robot_path_planner.py
```

This educational prototype uses Python 3.10+ and the standard library.

## Design and implementation

**Domain:** Multi-agent path planning

Breadth-first search explores grid positions indexed by time; prior routes reserve cells and directed edges to avoid collisions.

## Data contract and behavior

JSON defines width, height, wall coordinates and robot start/goal pairs. The planner returns a route per robot.

## Repository structure

| File | Responsibility |
|---|---|
| robot_path_planner.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_robot_path_planner.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Obstacle-aware search, vertex collision prevention and head-on edge swap prevention.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Use scalable search, robot motion limits, richer scheduling and formal validation before deployment.

## Advanced workflow

Coordinate time-reserved warehouse routes, verify all vertex and edge constraints, and calculate travel, wait and total makespan metrics.

The advanced workflow loads a structured scenario, executes the domain-specific pipeline, and returns a reproducible JSON report. It can be run independently of the original demonstration.

```sh
python report_cli.py --input examples/scenario.json --output report.json
python test_warehouse_simulation.py
```

### Extended structure

| File | Responsibility |
|---|---|
| `warehouse_simulation.py` | Domain-specific workflow and report logic |
| `report_cli.py` | JSON scenario validation, CLI and atomic report writing |
| `examples/scenario.json` | Reproducible input fixture |
| `test_warehouse_simulation.py` | Functional behavior, direct execution, CLI integration and malformed input tests |

The scenario data is illustrative and can be changed locally. The original and extended test suites run independently in continuous integration.

## Interactive development workbench

Launch the local HTTP service to edit the scenario and view live execution results in a web interface.

    python server.py --port 8000

Open http://127.0.0.1:8000. The interface loads the sample scenario, validates JSON and invokes the domain-specific workflow through the local API. Results can be exported as JSON. The service binds to loopback and is intended for local development.

### Local API

| Method | Endpoint | Response |
|---|---|---|
| GET | /api/info | Project metadata |
| GET | /api/scenario | Example input |
| POST | /api/run | Workflow execution report |

Integration verification: python test_server.py. The test starts an isolated local HTTP server, loads the frontend and scenario, submits a real workflow request, and checks invalid request handling.

## Modular architecture and engineering analysis

**Independent space-time reservation verifier for coordinated robot paths.** The domain-specific `path_verifier.py` module operates on the scenario data independently of the original implementation. Its result is included under `engineering_analysis` in every CLI and HTTP report. The analysis is local and uses the synthetic demonstration inputs in `examples/scenario.json`.

| Module | Responsibility |
|---|---|
| `robot_path_planner.py` | Core domain algorithms and models |
| `warehouse_simulation.py` | Scenario orchestration and combined report |
| `path_verifier.py` | Independent space-time reservation verifier for coordinated robot paths |
| `report_cli.py` | Offline command-line execution |
| `server.py` | Local HTTP API and web workbench |
| `client.py` | HTTP client with structured errors and report output |
| `test_robot_path_planner.py`, `test_warehouse_simulation.py` | Core and scenario checks |
| `test_path_verifier.py` | New analysis, report integration and input immutability |
| `test_server.py`, `test_client.py` | Real local HTTP integration tests |

Run the complete scenario offline:

```sh
python report_cli.py --input examples/scenario.json
```

Alternatively, start `python server.py --port 8000` in one terminal and run the client in another:

```sh
python client.py --port 8000 --input examples/scenario.json --output report.json
```

Run all tests with `python -m unittest discover` and the individual scripts listed in CI (the original assertion-based checks also run as standalone scripts).

## Concurrent scenario batches

`batch_runner.py` executes a bounded batch of up to 16 scenarios with up to four workers. Results retain input order, each successful scenario has a canonical SHA-256 input fingerprint, and an invalid entry does not abort unrelated entries. Example:

```sh
python batch_runner.py examples/batch.json --workers 2
```

The local HTTP API also accepts `POST /api/batch` with `{"items": [...], "workers": 2}`. Each item has an `id` and a `scenario` object. The client exposes `ScenarioClient.batch(items, workers)`; `test_batch_runner.py` verifies both local execution and live HTTP transport. Inputs and reports are not persisted unless an output is explicitly requested.
