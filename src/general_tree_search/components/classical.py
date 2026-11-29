"""
Classical (single-agent) search in GTS, following the reduction of search
problems to Max-only games: goal states are terminal with utility 1.

Selection descends from the root, so every node carries the best priority of
an open node in its subtree, and the cheapest goal found in its subtree.
BFS, DFS, A* and greedy best-first search differ only in the priority.
Path cost is the depth (unit step costs).
"""

import math

from general_tree_search import AgentDefinition
from general_tree_search.components.control import if_fully_expanded
from general_tree_search.search_tree import Node, children

INF = math.inf


def bfs_priority(depth, h):
    return depth


def astar_priority(depth, h):
    return depth + h


def greedy_priority(depth, h):
    return h


def get_dfs_priority(max_depth):
    def dfs_priority(depth, h):
        return -depth if depth < max_depth else INF

    return dfs_priority


def is_goal(node: Node):
    return node.state.is_terminal and node.state.utility == 1


def get_update(priority, heuristic):
    def update(agent, node: Node, children: list[Node]):
        closed = node.state.is_terminal or node.is_fully_expanded()
        own_priority = INF if closed else priority(node.depth, heuristic(node.state))
        own_goal_cost = node.depth if is_goal(node) else INF
        return {
            "priority": min([own_priority] + [c.values["priority"] for c in children]),
            "goal_cost": min([own_goal_cost] + [c.values["goal_cost"] for c in children]),
        }

    return update


def get_evaluate(update):
    def evaluate(agent, node: Node):
        return update(agent, node, [])

    return evaluate


def choose_lowest_priority(agent, node: Node, children: list[Node]):
    return min(children, key=lambda c: c.values["priority"])


def stop_at_optimal_goal(agent, root: Node):
    if "priority" not in root.values:
        return False
    return root.values["goal_cost"] <= root.values["priority"]


def stop_at_first_goal(agent, root: Node):
    if "priority" not in root.values:
        return False
    return root.values["goal_cost"] < INF or root.values["priority"] == INF


def extract_path(agent, root: Node):
    """Actions from the root to the cheapest goal found, or None if none was found."""
    if root.values.get("goal_cost", INF) == INF:
        return None
    path, node = [], root
    while not is_goal(node):
        node = min(children(node), key=lambda c: c.values["goal_cost"])
        path.append(node.generating_action)
    return path


def classical_search_agent(name, priority, heuristic=lambda state: 0, optimal=True):
    update = get_update(priority, heuristic)
    return AgentDefinition(
        should_terminate=stop_at_optimal_goal if optimal else stop_at_first_goal,
        should_select=if_fully_expanded,
        choose=choose_lowest_priority,
        evaluate=get_evaluate(update),
        update=update,
        get_solution=extract_path,
    ).to_agent_type(name)


def bfs_agent():
    return classical_search_agent("BFS", bfs_priority)


def dfs_agent(max_depth):
    return classical_search_agent("DFS", get_dfs_priority(max_depth), optimal=False)


def astar_agent(heuristic):
    return classical_search_agent("AStar", astar_priority, heuristic)


def greedy_agent(heuristic):
    return classical_search_agent("Greedy", greedy_priority, heuristic, optimal=False)
