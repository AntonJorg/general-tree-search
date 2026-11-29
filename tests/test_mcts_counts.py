"""
C5: revisiting a terminal node must count the visit once.
"""

import pytest

from general_tree_search.search_tree import children

AGENTS = ["MCTS", "MC_PV", "MC_MM", "MC_EV", "BFMM", "BF_UCT", "BF_SUM", "BF_SIM"]
SUM_AGENTS = ["MCTS", "MC_PV", "MC_EV", "BF_SUM"]
# MC_MM and BF_SIM back up single random rollouts with minimax, so other moves can
# also look like certain wins; failing to play the win is not evidence of a bug there
WIN_IN_ONE_AGENTS = SUM_AGENTS + ["BFMM", "BF_UCT"]

# Max (player 0) has three in column 0 and wins by playing column 0
WIN_IN_ONE = [0, 1, 0, 1, 0, 2]
ITERATIONS = 1500


@pytest.fixture
def win_in_one(make_state):
    state = make_state("connect_four", WIN_IN_ONE)
    assert state.result(0).is_terminal and state.result(0).utility == 1.0
    return state


@pytest.mark.parametrize("name", AGENTS)
def test_visit_counts_are_consistent(budget_agent, win_in_one, name):
    agent = budget_agent(name, ITERATIONS)
    root = agent.search(win_in_one)
    child_total = sum(c.values["sum_count"] for c in children(root))
    assert root.values["sum_count"] == child_total


@pytest.mark.parametrize("name", SUM_AGENTS)
def test_winning_terminal_child_keeps_its_value(budget_agent, win_in_one, name):
    agent = budget_agent(name, ITERATIONS)
    root = agent.search(win_in_one)
    winning = next(c for c in children(root) if c.generating_action == 0)
    assert winning.values["avg_utility"] > 0.9


@pytest.mark.parametrize("name", WIN_IN_ONE_AGENTS)
def test_plays_win_in_one(budget_agent, win_in_one, name):
    agent = budget_agent(name, ITERATIONS)
    root = agent.search(win_in_one)
    assert agent.get_solution(root) == 0

