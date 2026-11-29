import numpy as np


def hierarchical_ucb(utils, counts, opp_utils, opp_counts, total_matches):
    """
    Selects (agent_idx, opponent_idx). The opponent is chosen to minimise the
    selected agent's utility.
    """
    agent_ucb = utils / counts + np.sqrt(2 * np.log(total_matches) / counts)
    agent_idx = np.argmax(agent_ucb)

    opp_avg = opp_utils[agent_idx] / opp_counts[agent_idx]
    opp_ucb = (1 - opp_avg) + np.sqrt(
        2 * np.log(np.sum(opp_counts[agent_idx])) / opp_counts[agent_idx]
    )
    opp_idx = np.argmax(opp_ucb)

    return agent_idx, opp_idx


def agent_search(agent_names, play, n_games):
    """
    H-UCB search over agents. Each selected agent alternates between playing Max
    and Min, and is rewarded with its own utility.

    play(max_name, min_name) returns Max's utility, or None if the game failed,
    in which case the iteration is skipped.

    Returns a list of (max_name, min_name, max_utility, selected_name).
    """
    n = len(agent_names)

    # priors of 1 avoid division by zero
    utils = np.ones(n)
    counts = np.ones(n)
    opp_utils = np.ones((n, n))
    opp_counts = np.ones((n, n))
    times_selected = np.zeros(n, dtype=int)

    games = []
    for i in range(n_games):
        agent_idx, opp_idx = hierarchical_ucb(utils, counts, opp_utils, opp_counts, i + 1)
        agent, opponent = agent_names[agent_idx], agent_names[opp_idx]

        plays_max = times_selected[agent_idx] % 2 == 0
        max_name, min_name = (agent, opponent) if plays_max else (opponent, agent)

        max_utility = play(max_name, min_name)
        if max_utility is None:
            continue

        reward = max_utility if plays_max else 1 - max_utility
        times_selected[agent_idx] += 1
        utils[agent_idx] += reward
        counts[agent_idx] += 1
        opp_utils[agent_idx, opp_idx] += reward
        opp_counts[agent_idx, opp_idx] += 1

        games.append((max_name, min_name, max_utility, agent))

    return games
