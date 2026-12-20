import sys
import random
from itertools import count
import argparse
from multiprocessing import Pool

from agents import get_agents
from pairwise_rounds import parse_results
from games import get_game_names, get_initial_state
from retry import run_with_retries


parser = argparse.ArgumentParser()
parser.add_argument(
    "-t",
    "--search-time",
    type=float,
    default=1.0,
    help="Search time per agent (seconds)",
)
parser.add_argument(
    "-g",
    "--n-games",
    type=int,
    default=1,
    help="Number of games per agent pair",
)
parser.add_argument(
    "-w",
    "--n-workers",
    type=int,
    default=1,
    help="Number of worker processes",
)
parser.add_argument(
    "-c",
    "--continue_from",
    type=str,
    default=None,
    help="Output file to continue from",
)
parser.add_argument(
    "-r",
    "--max-attempts",
    type=int,
    default=5,
    help="Attempts per game before it is skipped (rerun with --continue_from to fill gaps)",
)
parser.add_argument(
    "-s",
    "--seed",
    type=int,
    default=0,
    help="Base seed; each game is seeded from it and the game's identity",
)

args = parser.parse_args()


agent_dict = get_agents(args.search_time)
game_names = get_game_names()

    
games_played = set()

if args.continue_from is not None:
    with open(args.continue_from, "r") as f:
        for game, a1, a2, _, rep in parse_results(f.read().splitlines()):
            games_played.add((game, a1, a2, rep))


def work_generator():
    idx = len(games_played)
    for rep in range(1, args.n_games + 1):
        for agent1_name in agent_dict:
            for agent2_name in agent_dict:
                for game_str in game_names:
                    if (game_str, agent1_name, agent2_name, rep) not in games_played:
                        idx += 1
                        yield (idx, game_str, agent1_name, agent2_name, rep)


def play_game(game_str, agent1_name, agent2_name, seed):
    random.seed(seed)
    agents = [
        agent_dict[agent1_name](),
        agent_dict[agent2_name](),
    ]

    state = get_initial_state(game_str)

    while not state.is_terminal:
        agent = agents[state.player]

        root = agent.search(state)
        action = agent.get_solution(root)

        state = state.result(action)

    return state.utility


def run_game(work_item):
    idx, game_str, agent1_name, agent2_name, rep = work_item
    attempt = count()
    utility = run_with_retries(
        lambda: play_game(
            game_str,
            agent1_name,
            agent2_name,
            f"{args.seed}:{game_str}:{agent1_name}:{agent2_name}:{rep}:{next(attempt)}",
        ),
        max_attempts=args.max_attempts,
        label=f"game {idx} ({game_str} {agent1_name} vs {agent2_name})",
    )
    if utility is None:
        return [idx, None]
    return [idx, game_str, agent1_name, agent2_name, str(utility), str(rep)]


# game repetitions * number of games * number of agents squared
n_work_items = args.n_games * len(game_names) * len(agent_dict) * len(agent_dict)

with Pool(args.n_workers) as p:
    for result in p.imap_unordered(run_game, work_generator()):
        idx, result = result[0], result[1:]
        if result == [None]:
            continue
        # output via stdout
        # collection/storage handled elsewhere
        print(
            " ".join(result),
            flush=True,
        )
        # print progress to stderr
        print(
            f"{idx / n_work_items * 100:.2f}%, ({idx}/{n_work_items})",
            file=sys.stderr,
            flush=True,
        )
