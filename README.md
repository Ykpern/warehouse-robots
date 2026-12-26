# Warehouse Robot Path Planner

Grid-based robot routing using breadth-first search with static obstacles and time reservations. Sequential priority planning prevents vertex collisions and head-on edge swaps in supported scenarios. No physical robots required.

## Run

```sh
python app.py warehouse.json
```

## Test

```sh
python test_app.py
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
| app.py | Core implementation and application entry point |
| README.md | Usage and project documentation |
| test_app.py | Automated functional checks |
| .github/workflows/tests.yml | GitHub Actions workflow |

## Test coverage

Obstacle-aware search, vertex collision prevention and head-on edge swap prevention.

The test suite runs locally without third-party dependencies or production credentials. Continuous integration executes the same project-level test command.

## Engineering trade-offs and next steps

This repository is a self-contained implementation prototype. For a larger or production deployment: Use scalable search, robot motion limits, richer scheduling and formal validation before deployment.
