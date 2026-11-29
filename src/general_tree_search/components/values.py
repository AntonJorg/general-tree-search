# Default value d shared by the minimax- and MCTS-style components
# (choose.py, evaluate.py, update.py, extract_solution.py). None is the
# paper's undefined minimax value *; the rest is MCTS's d = (0, 0, 0).
DEFAULT_VALUE = {
    "static_evaluation": None,
    "utility": 0.0,
    "sum_utility": 0.0,
    "sum_count": 0,
    "avg_utility": 0.0,
}
