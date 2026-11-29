from abc import abstractmethod
from typing import Protocol, Hashable


class GameState[T: Hashable](Protocol):
    """
    Protocol for objects representing game states (Definition 5).
    """

    utility: float
    player: int  # player to move: 0 = Max, 1 = Min
    applicable_actions: list[T]
    is_terminal: bool

    @abstractmethod
    def result(self, action: T) -> "GameState[T]": ...
