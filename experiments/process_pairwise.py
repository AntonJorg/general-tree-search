import argparse
import sys
from pathlib import Path
from collections import defaultdict
from datetime import datetime
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from pairwise_rounds import parse_results, complete_rounds


parser = argparse.ArgumentParser()
parser.add_argument("-i", "--input", required=True,
                    help="Input path")
parser.add_argument("-o", "--output", default="results/processed",
                    help="Output path")
parser.add_argument("--all-rounds", action="store_true",
                    help="Include incomplete rounds (by default only repetitions played by every pair and game are used)")

args = parser.parse_args()

input_path = Path(args.input)
assert input_path.is_file(), "Input must be a file!"

output_path = Path(args.output)
assert output_path.is_dir(), "Output must be a directory!"

ts = datetime.now().strftime("%Y_%m_%d_%H_%M")
out_dir = Path(output_path) / "pairwise_out"
out_dir.mkdir(parents=True, exist_ok=True)


with open(input_path, "r") as f:
    results = parse_results(f.read().splitlines())

if not args.all_rounds:
    n_games = len(results)
    results, rounds, round_size = complete_rounds(results)
    print(
        f"Using {len(rounds)} complete rounds of {round_size} games "
        f"({len(results)} of {n_games} games)",
        file=sys.stderr,
    )
    if not results:
        sys.exit("No complete rounds yet (use --all-rounds to include incomplete ones)")


totals = defaultdict(lambda: defaultdict(lambda: defaultdict(float)))
counts = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))

agent_totals = defaultdict(float)
agent_counts = defaultdict(int)

game_agent_totals = defaultdict(lambda: defaultdict(float))
game_agent_counts = defaultdict(lambda: defaultdict(int))

game_totals = defaultdict(float)
game_counts = defaultdict(int)


test = defaultdict(lambda: defaultdict(lambda: defaultdict(int)))

for game, a1, a2, u, _ in results:
    test[a1][a2][game] += 1

    totals[game][a1][a2] += u
    counts[game][a1][a2] += 1

    agent_totals[a1] += u
    agent_counts[a1] += 1

    game_agent_totals[game][a1] += u
    game_agent_counts[game][a1] += 1


    agent_totals[a2] += 1 - u
    agent_counts[a2] += 1

    game_agent_totals[game][a2] += 1 - u
    game_agent_counts[game][a2] += 1

    game_totals[game] += u
    game_counts[game] += 1


total_avg = {
    game: {
        a1: {
            a2: (totals[game][a1][a2] / counts[game][a1][a2])
            for a2 in totals[game][a1]
            if counts[game][a1][a2] > 0
        }
        for a1 in totals[game]
    }
    for game in totals
}

# Per-agent averages
agent_avg = {a: agent_totals[a] / agent_counts[a] for a in agent_totals}

# Per-game averages
per_game_avg = {
    game: {
        a: game_agent_totals[game][a] / game_agent_counts[game][a]
        for a in game_agent_totals[game]
    }
    for game in game_agent_totals
}

game_avg = {g: game_totals[g] / game_counts[g] for g in game_totals}


def save_bar(d: dict, out_dir: Path, name: str, *, percent=True):
    items = sorted(d.items(), key=lambda kv: kv[1], reverse=True)  # highest first
    labels = [k for k, _ in items]
    vals = np.array([v for _, v in items], dtype=float)
    if percent:
        vals *= 100.0

    fig, ax = plt.subplots(figsize=(16, 8))
    ax.bar(labels, vals)
    ax.set_title(name)
    ax.set_ylabel("Percent" if percent else "Value")
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    fig.tight_layout()

    path = out_dir / f"{name}.png"
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path

def save_heatmap(dd: dict, out_dir: Path, name: str, xlabel, ylabel, *, percent=True):
    # dd: {row_key: {col_key: value}}
    df = pd.DataFrame(dd).T

    # sort rows/cols by descending mean (highest = top/left)
    df = df.loc[df.mean(axis=1).sort_values(ascending=False).index]
    df = df[df.mean(axis=0).sort_values(ascending=False).index]

    df_plot = df * 100.0 if percent else df

    fig, ax = plt.subplots()
    sns.heatmap(
        df_plot,
        ax=ax,
        cmap="grey",
        annot=True,
        fmt=".1f" if percent else ".3g",
        linewidths=0.5,
        linecolor="black",
        linestyle="--",
        vmin=0,
        vmax=100,
        square=True,
    )
    ax.set_title(name)
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    #ax.set_aspect("equal", adjustable="box")
    fig.tight_layout()

    path = out_dir / f"{name}.png"
    fig.savefig(path, dpi=200)
    plt.close(fig)
    return path


plt.rcParams.update(
    {
        "font.family": "serif",
        "font.size": 12,
        # "font.weight": "bold",
        # "axes.labelweight": "bold",
        "mathtext.fontset": "cm",
        "mathtext.default": "regular",
    }
)

#save_bar(agent_avg, out_dir, "Average utility per agent", percent=True)
#save_heatmap(per_game_avg, out_dir, "per_game_averages_heatmap", "Agent", "Game", percent=True)
#save_bar(game_avg, out_dir, "Average utility per game (max player)", percent=True)
#save_heatmap(game_agent_counts, out_dir, "game_agent_counts_heatmap", "Agent", "Game", percent=False)
#
#for game, averages in total_avg.items():
#    save_heatmap(averages, out_dir, f"Game results: {game}", "Min player agent", "Max player agent", percent=True)

def agent_scores(avg_df):
    both_sides = (avg_df + (1 - avg_df.T)) / 2
    both_sides = both_sides[both_sides.index]
    return both_sides.where(~np.eye(len(both_sides), dtype=bool)).mean(axis=1)


def create_figure(avg_df, game_str):
    print(game_str)
    fig, axes = plt.subplots(1, 3, figsize=(17, 6))

    colors = plt.rcParams["axes.prop_cycle"].by_key()["color"]

    # barchart
    avg_utility_pr_agent = agent_scores(avg_df)
    
    ax = axes[0]
    ax.set_title("Avg. Utility vs. All Other Agents")

    ax.bar(
        avg_utility_pr_agent.index, 
        avg_utility_pr_agent,
        color=colors,
    )
    ax.set_xticks(avg_utility_pr_agent.index)
    ax.set_xticklabels(ax.get_xticklabels(), rotation=30, ha='right')

    ax.hlines([0.5], xmin=-0.5, xmax=len(avg_utility_pr_agent) - 0.5, linestyle="--", color="k", alpha=0.25)

    ax.set_xlabel("Agent")
    ax.set_ylabel("Avg. Utility")

    # VS plot
    vs_mcts = (avg_df["MCTS"] + 1 - avg_df.T["MCTS"]) / 2
    vs_bfmm = (avg_df["BFMM"] + 1 - avg_df.T["BFMM"]) / 2

    print("VS MCTS")
    print(list(vs_mcts))
    print("VS BFMM")
    print(list(vs_bfmm))


    ax = axes[1]
    ax.set_title("Avg. Utility vs. BF Minimax and MCTS")

    ax.plot([-0.1, 1.1], [-0.1, 1.1], linestyle="--", color="k", alpha=0.25)
    ax.plot([-0.1, 1.1], [0.5, 0.5], linestyle="--", color="k", alpha=0.25)
    ax.plot([0.5, 0.5], [-0.1, 1.1], linestyle="--", color="k", alpha=0.25)

    ax.scatter(vs_bfmm, vs_mcts, color=colors[:8], s=100)

    for xi, yi, label in zip(vs_bfmm, vs_mcts, vs_bfmm.index):
        ax.text(xi, yi + 0.02, label, fontsize=12, ha='center', va='bottom')

    ax.set_xlabel("Avg. Utility vs. BF Minimax")
    ax.set_ylabel("Avg. Utility vs. MCTS")

    ax.set_xlim(-0.1, 1.1)
    ax.set_ylim(-0.1, 1.1)

    # heatmap
    ax = axes[2]
    ax.set_title("Pairwise Avg. Utility")
    
    sns.heatmap(
        avg_df,
        ax=ax,
        cmap="viridis",
        annot=True,
        fmt=".2f",
        linewidths=0.5,
        linecolor="black",
        linestyle="--",
        vmin=0,
        vmax=1,
        square=True,
        cbar=False,
    )
    ax.set_xticklabels(ax.get_xticklabels(), rotation=30, ha='right')
    ax.set_yticklabels(ax.get_yticklabels(), rotation=0)

    ax.set_xlabel("Min player")
    ax.set_ylabel("Max player")

    fig.suptitle(game_str.replace("_", " ").title(), fontsize=24)

    plt.tight_layout()

    plt.subplots_adjust(bottom=0.15)

    plt.savefig(out_dir / f"{game_str}_results.pdf")

total_total_df = None
total_count_df = None


averages = {}


for game_str in totals.keys():
    game_totals = totals[game_str]
    game_counts = counts[game_str]

    total_df = pd.DataFrame(game_totals).T
    count_df = pd.DataFrame(game_counts).T

    total_total_df = total_df if total_total_df is None else total_total_df + total_df
    total_count_df = count_df if total_count_df is None else total_count_df + count_df

    avg_df = total_df / count_df

    #print(total_df)
    #print(total_df["MCTS"])
    #print(total_df.T["MCTS"])
    #print(50 - total_df.T["MCTS"])
    #exit()

    averages[game_str.replace("_", " ").title()] = agent_scores(avg_df)

    create_figure(avg_df, game_str)


avg_df = total_total_df / total_count_df
averages["Total"] = agent_scores(avg_df)

create_figure(avg_df, "all_games_aggregated")


df = pd.DataFrame(averages)
df.index.name = "Agent"
print(df.to_latex(float_format="%.2f"))

vs_mcts = [0.5, 0.5800000000000001, 0.32499999999999996, 0.73, 0.985, 1.0, 0.66, 0.34500000000000003]
vs_bfmm = [0.015000000000000013, 0.0, 0.0, 0.48000000000000004, 0.5, 0.53, 0.6399999999999999, 0.0]

fig, ax = plt.subplots(1, 1, figsize=(6, 6))

ax.set_title("Performance against MCTS and BF Minimax\n(Lines of Action)")

ax.plot([-0.1, 1.1], [-0.1, 1.1], linestyle="--", color="k", alpha=0.25)
ax.plot([-0.1, 1.1], [0.5, 0.5], linestyle="--", color="k", alpha=0.25)
ax.plot([0.5, 0.5], [-0.1, 1.1], linestyle="--", color="k", alpha=0.25)

ax.scatter(vs_bfmm, vs_mcts, marker="x", s=100, color="k")

names = [
    "MCTS",
    "MCTS w/\nPrincipal\nVariation",
    f"MCTS w/\n{r"$\mathit{Upd}_\mathit{MM}$"}",
    "MCTS w/\nStatic Evaluation",
    "BF Minimax",
    "BF Minimax\nw/ UCB",
    "BF Minimax\nw/ Total Utility",
    "BF Minimax\nw/ Rollouts",
]

dxs = [
    0.03,
    0.01,
    0.02,
    0,
    -0.03,
    0.03,
    0.03,
    0.02,
]

dys = [
    0,
    0.02,
    -0.02,
    0.03,
    0,
    0,
    0,
    0.01,
]

has = [
    "left",
    "center",
    "left",
    "center",
    "right",
    "left",
    "left",
    "left",
]

vas = [
    "center",
    "bottom",
    "top",
    "bottom",
    "center",
    "center",
    "center",
    "bottom",
]

for xi, yi, label, dx, dy, ha, va in zip(vs_bfmm, vs_mcts, names, dxs, dys, has, vas):
    ax.text(xi + dx, yi + dy, label, fontsize=12, ha=ha, va=va)

ax.set_xlabel("Avg. Utility vs. BF Minimax")
ax.set_ylabel("Avg. Utility vs. MCTS")

ax.set_xlim(-0.1, 1.1)
ax.set_ylim(-0.1, 1.1)

plt.savefig(out_dir / "lines_of_action_vs_plot.pdf")