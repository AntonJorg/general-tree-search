"""
Classical search as GTS agents: BFS and A* find shortest paths, DFS finds a
path within its depth limit, and every returned path reaches the goal.
"""

import random
from collections import deque

import pytest

from general_tree_search.components.classical import astar_agent, bfs_agent, dfs_agent
from general_tree_search.games import GridWorldState
from general_tree_search.games.gridworld import Cell


def manhattan_to_goal(state):
    i, j = state.player_position
    return min(abs(i - gi) + abs(j - gj) for gi, gj in state.goal_positions)


def shortest_distance(state):
    """Graph BFS over grid positions, independent of GTS."""
    seen, queue = {state.player_position}, deque([(state, 0)])
    while queue:
        s, d = queue.popleft()
        if s.is_terminal:
            return d
        for a in s.applicable_actions:
            t = s.result(a)
            if t.player_position not in seen:
                seen.add(t.player_position)
                queue.append((t, d + 1))
    return None


def follow(state, path):
    for action in path:
        assert action in state.applicable_actions
        state = state.result(action)
    return state


def search(agent_type, state):
    agent = agent_type()
    return agent, agent.get_solution(agent.search(state))


def random_worlds(n, max_distance=6):
    rng = random.Random(0)
    worlds = []
    while len(worlds) < n:
        world = [[Cell.WALL if rng.random() < 0.25 else Cell.EMPTY for _ in range(5)] for _ in range(5)]
        cells = [(i, j) for i in range(5) for j in range(5) if world[i][j] == Cell.EMPTY]
        if len(cells) < 2:
            continue
        start, goal = rng.sample(cells, 2)
        world[goal[0]][goal[1]] = Cell.GOAL
        state = GridWorldState(start, world)
        distance = shortest_distance(state)
        if distance is not None and distance <= max_distance:
            worlds.append((state, distance))
    return worlds


CASES = [(GridWorldState(), 5)] + random_worlds(15)


@pytest.mark.parametrize("state, distance", CASES)
@pytest.mark.parametrize("make_agent", [bfs_agent, lambda: astar_agent(manhattan_to_goal)], ids=["BFS", "A*"])
def test_finds_shortest_path(make_agent, state, distance):
    _, path = search(make_agent(), state)
    assert len(path) == distance
    assert follow(state, path).is_terminal


@pytest.mark.parametrize("state, distance", CASES)
def test_dfs_finds_path_within_depth_limit(state, distance):
    _, path = search(dfs_agent(max_depth=distance + 4), state)
    assert distance <= len(path) <= distance + 4
    assert follow(state, path).is_terminal


def test_dfs_without_solution_in_depth_limit_returns_none():
    _, path = search(dfs_agent(max_depth=4), GridWorldState())
    assert path is None


def test_astar_uses_fewer_iterations_than_bfs():
    bfs, _ = search(bfs_agent(), GridWorldState())
    astar, _ = search(astar_agent(manhattan_to_goal), GridWorldState())
    assert astar.search_stats["iterations"] < bfs.search_stats["iterations"]
