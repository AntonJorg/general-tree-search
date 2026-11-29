"""
C10: budget_termination must stop the search after the given number of iterations.
"""

import pytest

from test_mcts_counts import AGENTS


@pytest.mark.parametrize("name", AGENTS)
def test_budget_termination_stops_after_budget(budget_agent, make_state, name):
    agent = budget_agent(name, 300)
    root = agent.search(make_state("connect_four", [3, 3, 2]))
    assert agent.search_stats["iterations"] == 300
    assert root.values["sum_count"] == 300
