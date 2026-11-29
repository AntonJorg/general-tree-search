import argparse
from pathlib import Path
from collections import defaultdict
from datetime import datetime
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

from games import get_game_names
from agents import get_agents

parser = argparse.ArgumentParser()
parser.add_argument("-i", "--input", required=True,
                    help="Input path")
parser.add_argument("-o", "--output", default="results/processed",
                    help="Output path")

args = parser.parse_args()

input_path = Path(args.input)
assert input_path.is_file(), "Input must be a file!"

output_path = Path(args.output)
assert output_path.is_dir(), "Output must be a directory!"

ts = datetime.now().strftime("%Y_%m_%d_%H_%M")
out_dir = Path(output_path) / "agent_search_out"
out_dir.mkdir(parents=True, exist_ok=True)



with open(input_path, "r") as f:
    data = f.read()
    data = data.splitlines()

searches = {game_name: np.zeros((8, 250)) for game_name in get_game_names()}

agent_idx = {n: i for i, n in enumerate(get_agents(1.0).keys())}

idx = 0
prev_game = None
for i, line in enumerate(data):
    game, a1, a2, u, selected = line.split()

    if game != prev_game:
        idx = 0
        prev_game = game
    else:
        idx += 1

    searches[game][agent_idx[selected], idx] = 1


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

for game_str, search in searches.items():
    print(game_str)
    
    search = np.cumsum(search, axis=1)
    fig, ax = plt.subplots(1, 1, figsize=(12, 4))


    max_idx = np.argmax(search[:, -1])
    
    for name, idx in agent_idx.items():
        if idx == max_idx:
            print("max:", name)
        ax.plot(search[idx], label=name)
    ax.legend()
    ax.grid()

    fig.suptitle(game_str.replace("_", " ").title(), fontsize=24)

    fig.tight_layout()

    plt.savefig(out_dir / f"{game_str}_agent_search.pdf")
