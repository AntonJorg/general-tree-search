"""
C2: static evaluations must be from Max's (player 0's) perspective, whoever is to move.

The reference evaluations below read player 0's observation and use plane layouts
that are verified independently by the layout tests in this file.
"""

import random

import numpy as np
import pytest

from games import get_initial_state
from general_tree_search.components.evaluate import count_lines, movable_stones, static_evaluation


def observation(state, player):
    game = state.state.get_game()
    shape = game.observation_tensor_shape()
    return np.array(state.state.observation_tensor(player)).reshape(shape)


def sigmoid(x):
    return 1 / (1 + np.exp(-x))


def weighted_lines(board, weights):
    counts = count_lines(board, list(weights))
    return sum(weights[k] * counts[k] for k in counts)


# plane indices in player 0's observation, (max planes, min planes)
LAYOUTS = {
    "connect_four": (1, 0),
    "pentago": (0, 1),
    "y": (0, 1),
    "clobber": (0, 1),
}


def reference_y(obs):
    board = obs[0] - obs[1]
    for size in range(board.shape[0] - 1, 0, -1):
        reduced = np.zeros((size, size))
        for i in range(size):
            for j in range(size - i):
                p1, p2, p3 = board[i, j], board[i, j + 1], board[i + 1, j]
                reduced[i, j] = 0.5 * (p1 + p2 + p3 - p1 * p2 * p3)
        board = reduced
    return max(min((board[0, 0] + 1) * 0.5, 1), 0)


def reference_evaluation(game_str, state):
    obs = observation(state, 0)
    if game_str == "connect_four":
        return sigmoid(weighted_lines(obs[1], {2: 1, 3: 5}) - weighted_lines(obs[0], {2: 1, 3: 5}))
    if game_str == "pentago":
        w = {2: 1, 3: 5, 4: 13}
        return sigmoid(weighted_lines(obs[0], w) - weighted_lines(obs[1], w))
    if game_str == "clobber":
        return sigmoid(movable_stones(obs[0], obs[1]) - movable_stones(obs[1], obs[0]))
    if game_str == "checkers":
        max_score = obs[0].sum() + 5 * obs[1].sum()
        min_score = obs[3].sum() + 5 * obs[2].sum()
        return sigmoid(max_score - min_score)
    if game_str == "y":
        return reference_y(obs)
    raise ValueError(game_str)


# --- layout tests: verify the plane semantics the reference relies on ---


@pytest.mark.parametrize("game_str", ["connect_four", "pentago", "y"])
def test_placement_game_layout(game_str):
    # after an odd number k of placements, player 0 has (k+1)/2 stones, player 1 (k-1)/2
    max_plane, min_plane = LAYOUTS[game_str]
    state = get_initial_state(game_str)
    for k in range(1, 8):
        state = state.result(random.choice(state.applicable_actions))
        if k % 2 == 1:
            obs = observation(state, 0)
            assert obs[max_plane].sum() == (k + 1) // 2
            assert obs[min_plane].sum() == (k - 1) // 2


def test_clobber_layout():
    # every move captures one opposing stone, so after odd k moves player 1 has lost one more
    max_plane, min_plane = LAYOUTS["clobber"]
    state = get_initial_state("clobber")
    for k in range(1, 8):
        state = state.result(random.choice(state.applicable_actions))
        if k % 2 == 1:
            obs = observation(state, 0)
            assert obs[max_plane].sum() == 32 - (k - 1) // 2
            assert obs[min_plane].sum() == 32 - (k + 1) // 2


def test_checkers_men_layout():
    state = get_initial_state("checkers")
    obs = observation(state, 0)
    # player 0 moves first; its pieces start on ranks 1-3, i.e. rows 5-7 of the tensor
    first_move = state.state.action_to_string(0, state.applicable_actions[0])
    assert 8 - int(first_move[1]) in np.nonzero(obs[0])[0]
    assert set(np.nonzero(obs[0])[0]) == {5, 6, 7}
    assert set(np.nonzero(obs[3])[0]) == {0, 1, 2}


def test_checkers_kings_layout():
    # when a move increases the number of kings, the new king belongs to the mover
    seen = set()
    for _ in range(200):
        state = get_initial_state("checkers")
        while not state.is_terminal and len(seen) < 2:
            before = observation(state, 0)
            mover = state.state.current_player()
            state = state.result(random.choice(state.applicable_actions))
            if state.is_terminal:
                break
            after = observation(state, 0)
            if after[1].sum() > before[1].sum():
                assert mover == 0
                seen.add(0)
            if after[2].sum() > before[2].sum():
                assert mover == 1
                seen.add(1)
        if len(seen) == 2:
            break
    assert seen == {0, 1}, "did not observe promotions for both players"


@pytest.mark.parametrize("game_str", ["breakthrough", "lines_of_action", "oware"])
def test_absolute_observation_games_are_observer_independent(game_str):
    state = get_initial_state(game_str)
    for _ in range(30):
        if state.is_terminal:
            break
        assert np.array_equal(observation(state, 0), observation(state, 1))
        state = state.result(random.choice(state.applicable_actions))


# --- the actual C2 tests ---


@pytest.mark.parametrize("game_str", ["connect_four", "pentago", "checkers", "clobber", "y"])
def test_evaluation_is_from_max_perspective(game_str):
    wrong = {0: 0, 1: 0}
    total = {0: 0, 1: 0}
    for _ in range(5):
        state = get_initial_state(game_str)
        while not state.is_terminal:
            mover = state.state.current_player()
            total[mover] += 1
            wrong[mover] += abs(static_evaluation(state) - reference_evaluation(game_str, state)) > 1e-9
            state = state.result(random.choice(state.applicable_actions))

    assert wrong == {0: 0, 1: 0}, (
        f"wrong evaluations: Max to move {wrong[0]}/{total[0]}, Min to move {wrong[1]}/{total[1]}"
    )


@pytest.mark.parametrize(
    "actions, mover",
    [
        ([0, 1, 0, 3, 0], "Min"),
        ([0, 1, 0, 3, 0, 6], "Max"),
    ],
)
def test_connect_four_max_ahead_scores_above_half(make_state, actions, mover):
    # Max has a vertical three in column 0; Min has only isolated stones
    state = make_state("connect_four", actions)
    assert (state.state.current_player() == 0) == (mover == "Max")
    assert static_evaluation(state) > 0.5
