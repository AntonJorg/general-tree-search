from general_tree_search.games.base import GameState
from general_tree_search.games.connectfour import ConnectFourState
from general_tree_search.games.dummy import DummyState
from general_tree_search.games.gridworld import GridWorldState


class PySpielState:
    def __init__(self, state, moves=0, max_length=None):
        self.state = state
        self.max_length = max_length or state.get_game().max_game_length()

        # OpenSpiel's Oware can reach its maximum length without being terminal,
        # and then refuses further moves; such a game is a draw.
        at_limit = not state.is_terminal() and state.move_number() >= self.max_length

        self.applicable_actions = [] if at_limit else state.legal_actions()
        self.is_terminal = at_limit or state.is_terminal()
        self.utility = 0.5 if at_limit else (state.rewards()[0] + 1) / 2
        self.player = state.current_player()

        self.moves = moves

    def result(self, action):
        new_state = self.state.clone()
        new_state.apply_action(action)

        return PySpielState(new_state, self.moves + 1, self.max_length)

    def __repr__(self):
        return repr(self.state)