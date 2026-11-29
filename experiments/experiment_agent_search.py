import argparse
import random
from itertools import count
from multiprocessing import Pool


from agents import get_agents
from games import get_game_names, get_initial_state
from retry import run_with_retries
from hucb import agent_search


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
    help="Attempts per game before that search iteration is skipped",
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

def run_game_sync(agent1, agent2, game_str, seed):
    random.seed(seed)
    pair = (agent1(), agent2())
    state = get_initial_state(game_str)

    while not state.is_terminal:
        agent = pair[state.player]
        root = agent.search(state)
        action = agent.get_solution(root)
        state = state.result(action)

    return state.utility


def search_game(game_str):
    iteration = count()

    def play(max_name, min_name):
        i, attempt = next(iteration), count()
        return run_with_retries(
            lambda: run_game_sync(
                agent_dict[max_name],
                agent_dict[min_name],
                game_str,
                f"{args.seed}:{game_str}:{i}:{next(attempt)}",
            ),
            max_attempts=args.max_attempts,
            label=f"{game_str} {max_name} vs {min_name}",
        )

    games = agent_search(list(agent_dict), play, args.n_games)
    return [f"{game_str} {mx} {mn} {u} {selected}" for mx, mn, u, selected in games]


with Pool(args.n_workers) as p:
    for result in p.imap_unordered(search_game, game_names):
        # output via stdout
        # collection/storage handled elsewhere
        print(
            "\n".join(result),
            flush=True,
        )
        # print progress to stderr
        #print(
        #    f"{idx / n_work_items * 100:.2f}%, ({idx}/{n_work_items})",
        #    file=sys.stderr,
        #    flush=True,
        #)
