from general_tree_search.games import GridWorldState
from general_tree_search.components.classical import (
    astar_agent,
    bfs_agent,
    dfs_agent,
)


def manhattan_to_goal(state):
    i, j = state.player_position
    return min(abs(i - gi) + abs(j - gj) for gi, gj in state.goal_positions)


agents = {
    "BFS": bfs_agent(),
    "DFS (depth limit 12)": dfs_agent(max_depth=12),
    "A*": astar_agent(manhattan_to_goal),
}

start = GridWorldState()
print(start, "\n")

for name, agent_type in agents.items():
    agent = agent_type()
    path = agent.get_solution(agent.search(start))
    iterations = int(agent.search_stats["iterations"])
    print(f"{name}: {len(path)} steps, {iterations} iterations")
    print("  " + " ".join(action.name for action in path))
