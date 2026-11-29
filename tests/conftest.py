import random

import numpy as np
import pytest

from agents import get_agents
from games import get_initial_state


@pytest.fixture(autouse=True)
def seed():
    random.seed(0)
    np.random.seed(0)


@pytest.fixture
def make_state():
    """Build a PySpielState by applying a fixed list of actions from the initial state."""

    def _make_state(game_str, actions=()):
        state = get_initial_state(game_str)
        for action in actions:
            state = state.result(action)
        return state

    return _make_state


@pytest.fixture
def budget_agent():
    """
    Instantiate one of the paper's agents with an iteration budget instead of the
    CPU-time budget, so searches are deterministic under a fixed seed.
    The root's sum_count is incremented exactly once per GTS iteration.
    """

    def _budget_agent(name, iterations):
        cls = get_agents(1.0)[name]

        def should_terminate(agent, root):
            return root.values["sum_count"] >= iterations

        return type(f"{name}_budget", (cls,), {"should_terminate": should_terminate})()

    return _budget_agent
