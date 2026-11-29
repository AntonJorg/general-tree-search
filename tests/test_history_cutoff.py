"""
C6: a game decided on its last possible move must keep its result,
not be turned into a draw by the max-history cutoff.
"""

import random

import pyspiel
import pytest

from games import game_configs, get_initial_state


def find_last_move_win(game_str, attempts=3000):
    """Return the actions of a random game that is decided exactly at max_history_length."""
    game = pyspiel.load_game(game_str, game_configs[game_str])
    limit = game.max_history_length()
    for _ in range(attempts):
        state = game.new_initial_state()
        actions = []
        while not state.is_terminal():
            action = random.choice(state.legal_actions())
            actions.append(action)
            state.apply_action(action)
        if len(actions) == limit and state.rewards()[0] != 0:
            return actions, (state.rewards()[0] + 1) / 2
    return None, None


@pytest.mark.parametrize("game_str", ["y", "pentago"])
def test_last_move_win_is_not_a_draw(game_str):
    actions, expected = find_last_move_win(game_str)
    if actions is None:
        pytest.skip("no last-move win found in the sampled games")

    state = get_initial_state(game_str)
    for action in actions:
        state = state.result(action)

    assert state.is_terminal
    assert state.utility == expected


def test_y_never_draws():
    for _ in range(30):
        state = get_initial_state("y")
        while not state.is_terminal:
            state = state.result(random.choice(state.applicable_actions))
        assert state.utility in (0.0, 1.0)
