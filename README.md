# General Tree Search (GTS)

This repository contains the implementation of **General Tree Search (GTS)**, a unified framework for game-playing agents presented in our paper 'A Generalised Approach to Search Algorithms in Games,' as well as scripts for reproducing the experiments.

## Overview

GTS modularizes adversarial tree search into four steps—**selection**, **expansion**, **evaluation**, and **backpropagation**—allowing hybrid algorithms such as MiniMax, MCTS, and Best-First MiniMax to be instantiated within the same framework.

It also generalises to classical search, allowing for the implementation of BFS, DFS, A*, AND-OR search, etc.

## Features

- Modular agent construction via component functions
- Built-in agents: Best-First Minimax, MCTS, and 6 hybrids
- Bandit-based search over agent space (Hierarchical UCB)
- PySpiel compatibility (see experiments)

## Requirements

- Python >= 3.13
- Dependencies: `numpy`, `matplotlib`, etc.

## Usage

To reproduce the pairwise matchup experiment, run the following:

```bash
uv run experiments/experiment_pairwise.py
```

Followed by:

```bash
uv run experiments/process_pairwise.py
```

Use `--help` to see available CLI parameters.

For the agent search experiment, run:

```bash
uv run experiments/experiment_agent_search.py
```

Followed by:

```bash
uv run experiments/process_agent_search.py
```

To use the data obtained when we ran the experiments for the paper, point the processing scripts at the corresponding files in `results/raw`.

## Agent Configuration

In the article we consider Best-First MiniMax and MCTS, and use them to create 6 hybrid algorithms.

Each agent is defined by a triple of component functions (see Section 4 and Table 1 in the article for descriptions):

| Agent ID      | CHOOSE | EVALUATE | UPDATE |
|---------------|--------|----------|--------|
| `MCTS`        | `UCT`  | `SIM`    | `SUM`  |
| `BFMM`        | `PV`   | `EVAL`   | `MM`   |
| `BF_SIM`      | `PV`   | `SIM`    | `MM`   |
| `MCTS_PV`     | `PV`   | `SIM`    | `SUM`  |
| `MCTS_EVAL`   | `UCT`  | `EVAL`   | `SUM`  |
| `BF_UCT`      | `UCT`  | `EVAL`   | `MM`   |
| `BF_SUM`      | `PV`   | `EVAL`   | `SUM`  |
| `MCTS_MM`     | `UCT`  | `SIM`    | `MM`   |

See [`experiments/agents.py`](./experiments/agents.py) for implementation details.

## Zero sum vs Constant sum

The article uses a strict zero-sum definition for games, where $U(s, MAX) + U(s, MIN) = 0$ must hold for all terminal states.
For implementation reasons, this repository uses utilities on $[0, 1]$, and is constant-sum: $U(s, MAX) + U(s, MIN) = 1$.
Zero-sum and constant-sum is theoretically equivalent, so this poses no issues.

## Citation

TBD after publication.
