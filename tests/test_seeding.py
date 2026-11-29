"""
C9: Python's random module is the only source of randomness, so seeding it
makes a game reproducible when the search uses an iteration budget.
"""

import random

import pytest

from games import get_initial_state


def play(budget_agent, game_str, names, seed):
    random.seed(seed)
    agents = [budget_agent(name, 50) for name in names]
    state = get_initial_state(game_str)
    actions = []
    while not state.is_terminal:
        agent = agents[state.player]
        action = agent.get_solution(agent.search(state))
        actions.append(action)
        state = state.result(action)
    return actions, state.utility


@pytest.mark.parametrize("game_str", ["connect_four", "checkers"])
def test_same_seed_same_game(budget_agent, game_str):
    names = ["MCTS", "BF_UCT"]
    assert play(budget_agent, game_str, names, "a") == play(budget_agent, game_str, names, "a")


def test_different_seeds_differ(budget_agent):
    names = ["MCTS", "MCTS"]
    games = {tuple(play(budget_agent, "connect_four", names, s)[0]) for s in "abcd"}
    assert len(games) > 1
