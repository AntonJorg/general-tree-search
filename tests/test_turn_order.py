"""
C4: Max/Min must follow the player to move, not move-count parity.
OpenSpiel checkers lets one player make several consecutive moves (multi-jumps).
"""

import random

import pytest

from games import get_game_names, get_initial_state
from general_tree_search.search_tree import Node


@pytest.mark.parametrize("game_str", get_game_names())
def test_is_max_node_matches_player_to_move(game_str):
    mismatches = 0
    plies = 0
    for _ in range(3):
        state = get_initial_state(game_str)
        while not state.is_terminal:
            node = Node(state, parent=None, generating_action=None, values={})
            plies += 1
            mismatches += node.is_max_node() != (state.state.current_player() == 0)
            state = state.result(random.choice(state.applicable_actions))

    assert mismatches == 0, f"{mismatches}/{plies} plies labelled with the wrong player"
