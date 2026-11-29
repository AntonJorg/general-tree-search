"""
C1: per-agent scores must average each agent's results as Max and as Min
(self-play excluded). Runs process_pairwise.py on synthetic raw results
and parses the LaTeX table it prints.
"""

import os
import re
import subprocess
import sys
from pathlib import Path

import pytest

SCRIPT = Path(__file__).parents[1] / "experiments" / "process_pairwise.py"

# the script's plots assume all 8 agents are present
AGENTS = ["MCTS", "MC_PV", "MC_MM", "MC_EV", "BFMM", "BF_UCT", "BF_SUM", "BF_SIM"]


def run_scoring(tmp_path, utility):
    """utility(a1, a2) gives the Max player's result for a1 (Max) vs a2 (Min)."""
    raw = tmp_path / "raw.out"
    raw.write_text(
        "".join(
            f"connect_four {a1} {a2} {utility(a1, a2)}\n"
            for a1 in AGENTS
            for a2 in AGENTS
            for _ in range(10)
        )
    )
    out = tmp_path / "out"
    out.mkdir()
    proc = subprocess.run(
        [sys.executable, str(SCRIPT), "-i", str(raw), "-o", str(out)],
        capture_output=True,
        text=True,
        env=os.environ | {"MPLBACKEND": "Agg"},
        check=True,
    )

    # table rows look like: "MCTS & 0.50 & 0.50 \\"  (per-game column, then Total)
    scores = {}
    for line in proc.stdout.splitlines():
        match = re.match(r"^\s*(\w+)\s*&(.*)\\\\", line)
        if match and match.group(1) in AGENTS:
            scores[match.group(1)] = [float(x) for x in match.group(2).split("&")]
    assert set(scores) == set(AGENTS)
    return scores


def test_max_always_wins_gives_equal_scores(tmp_path):
    # every game is won by whoever plays Max, so all agents are equally strong
    scores = run_scoring(tmp_path, lambda a1, a2: 1.0)
    for agent in AGENTS:
        assert scores[agent] == pytest.approx([0.5, 0.5]), agent


def test_stronger_agent_wins_from_both_sides(tmp_path):
    # MCTS wins every game whichever side it plays; all other games are draws.
    # Self-play results (MCTS vs MCTS = Max win) must be ignored.
    def utility(a1, a2):
        if a1 == a2 == "MCTS":
            return 1.0
        if a1 == "MCTS":
            return 1.0
        if a2 == "MCTS":
            return 0.0
        return 0.5

    scores = run_scoring(tmp_path, utility)
    assert scores["MCTS"] == pytest.approx([1.0, 1.0])
    for agent in AGENTS[1:]:
        # 0 against MCTS, 0.5 against the 6 others
        assert scores[agent] == pytest.approx([3 / 7, 3 / 7], abs=0.005), agent
