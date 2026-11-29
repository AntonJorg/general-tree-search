"""
C1: the agent search must rank agents by their play as both Max and Min.
"""

from collections import Counter

from hucb import agent_search

AGENTS = ["MCTS", "MC_PV", "MC_MM", "MC_EV", "BFMM", "BF_UCT", "BF_SUM", "BF_SIM"]


def test_selected_agent_alternates_sides():
    games = agent_search(AGENTS, lambda mx, mn: 0.5, 200)
    for agent in AGENTS:
        own = [(mx, mn) for mx, mn, u, selected in games if selected == agent]
        for i, (mx, mn) in enumerate(own):
            if mx != mn:
                assert (mx == agent) == (i % 2 == 0), (agent, i)


def test_max_advantage_does_not_favour_any_agent():
    # Max always wins, so all agents are equally strong over both sides
    games = agent_search(AGENTS, lambda mx, mn: 1.0, 400)
    selected = Counter(s for *_, s in games)
    assert max(selected.values()) - min(selected.values()) <= 2


def test_finds_agent_that_wins_from_both_sides():
    # BF_UCT wins from both sides; everyone else, MCTS included, only wins as Max.
    # As Max, MCTS and BF_UCT are equally strong, so a Max-only search can't separate them.
    def play(mx, mn):
        if mn == "BF_UCT" and mx != "BF_UCT":
            return 0.0
        return 1.0

    games = agent_search(AGENTS, play, 250)
    selected = Counter(s for *_, s in games)
    assert selected.most_common(1)[0][0] == "BF_UCT"


def test_failed_games_are_skipped():
    calls = []

    def play(mx, mn):
        calls.append((mx, mn))
        return None if len(calls) % 3 == 0 else 0.5

    games = agent_search(AGENTS, play, 30)
    assert len(calls) == 30
    assert len(games) == 20
