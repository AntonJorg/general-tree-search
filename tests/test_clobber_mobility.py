"""
C3: the Clobber heuristic must carry information. Material is fixed by move
parity (every move captures one stone), so mobility is used instead.
"""

import random

from games import get_initial_state
from general_tree_search.components.evaluate import movable_stones, static_evaluation
from test_evaluation import observation


def test_movable_stones_match_legal_move_sources():
    for _ in range(10):
        state = get_initial_state("clobber")
        while not state.is_terminal:
            obs = observation(state, 0)
            own, opp = (obs[0], obs[1]) if state.player == 0 else (obs[1], obs[0])
            sources = {
                state.state.action_to_string(state.player, a)[:2]
                for a in state.applicable_actions
            }
            assert movable_stones(own, opp) == len(sources)
            state = state.result(random.choice(state.applicable_actions))


def test_evaluation_is_not_determined_by_player_to_move():
    values = {0: set(), 1: set()}
    for _ in range(10):
        state = get_initial_state("clobber")
        while not state.is_terminal:
            values[state.player].add(round(static_evaluation(state), 6))
            state = state.result(random.choice(state.applicable_actions))
    assert len(values[0]) > 2 and len(values[1]) > 2
