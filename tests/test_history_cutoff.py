"""
C6: a game decided on its last possible move must keep its result,
not be turned into a draw by the max-history cutoff.
"""

import random
import re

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


def oware_game_reaching_limit(seed=1):
    """Actions of an Oware game that reaches max_game_length without ending (captures avoided)."""
    game = pyspiel.load_game("oware", game_configs["oware"])
    scores = lambda s: re.findall(r"score = (\d+)", str(s))
    rng = random.Random(seed)
    for _ in range(20):
        state, actions = game.new_initial_state(), []
        while not state.is_terminal() and len(actions) < game.max_game_length():
            quiet = [
                a for a in state.legal_actions()
                if scores(state.child(a)) == scores(state)
            ]
            actions.append(rng.choice(quiet or state.legal_actions()))
            state.apply_action(actions[-1])
        if not state.is_terminal():
            return actions
    pytest.skip("no Oware game reached the length limit")


def test_oware_at_length_limit_is_a_draw():
    actions = oware_game_reaching_limit()

    state = get_initial_state("oware")
    for action in actions[:-1]:
        state = state.result(action)
    assert not state.is_terminal

    state = state.result(actions[-1])
    assert not state.state.is_terminal()
    assert state.is_terminal
    assert state.applicable_actions == []
    assert state.utility == 0.5
