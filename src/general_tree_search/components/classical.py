"""
Classical (single-agent) search in GTS, following the reduction of search
problems to Max-only games: goal states are terminal with utility 1.

Selection descends from the root, so every node carries
  p_loc: its own priority, fixed by Evaluate,
  p:     the best priority of an open (not fully expanded) node in its subtree,
  c:     the cost of the cheapest goal found in its subtree.
Choose follows the child with the lowest p (principal variation) and Update
takes minimums, so BFS, DFS, A* and greedy best-first search differ only in
Evaluate's priority, plus the stopping rule. Path cost is the depth (unit
step costs). The root is never evaluated, so its default value
(p_loc, p, c) = (-inf, -inf, inf) keeps the search going until it has
been expanded.
"""

import math

from general_tree_search import AgentDefinition
from general_tree_search.components.control import if_fully_expanded
from general_tree_search.search_tree import Node, children

INF = math.inf
DEFAULT_VALUE = {"p_loc": -INF, "p": -INF, "c": INF}


def goal_cost(node: Node):
    return node.depth if node.state.is_terminal and node.state.utility == 1 else INF


def get_evaluate(local_priority):
    def evaluate(agent, node: Node):
        p_loc = INF if node.state.is_terminal else local_priority(node)
        return {
            "p_loc": p_loc,
            "p": INF if node.is_fully_expanded() else p_loc,
            "c": goal_cost(node),
        }

    return evaluate


def update(agent, node: Node, children: list[Node]):
    p_loc = node.values["p_loc"]
    own = INF if node.is_fully_expanded() else p_loc
    return {
        "p_loc": p_loc,
        "p": min([own] + [c.values["p"] for c in children]),
        "c": min([node.values["c"]] + [c.values["c"] for c in children]),
    }


def choose_principal_variation(agent, node: Node, children: list[Node]):
    return min(children, key=lambda c: c.values["p"])


def stop_at_optimal_goal(agent, root: Node):
    """Stop when no open node can lead to a cheaper goal than the best one found."""
    return root.values["c"] <= root.values["p"]


def stop_at_first_goal(agent, root: Node):
    return root.values["c"] < INF or root.values["p"] == INF


def extract_path(agent, root: Node):
    """Actions from the root to the cheapest goal found, or None if none was found."""
    if root.values["c"] == INF:
        return None
    path, node = [], root
    while goal_cost(node) == INF:
        node = min(children(node), key=lambda c: c.values["c"])
        path.append(node.generating_action)
    return path


def classical_search_agent(name, local_priority, should_terminate):
    return AgentDefinition(
        should_terminate=should_terminate,
        should_select=if_fully_expanded,
        choose=choose_principal_variation,
        evaluate=get_evaluate(local_priority),
        update=update,
        get_solution=extract_path,
        default_value=DEFAULT_VALUE,
    ).to_agent_type(name)


def bfs_agent():
    return classical_search_agent("BFS", lambda node: node.depth, stop_at_first_goal)


def dfs_agent(max_depth):
    def priority(node):
        return -node.depth if node.depth < max_depth else INF

    return classical_search_agent("DFS", priority, stop_at_first_goal)


def astar_agent(heuristic):
    def priority(node):
        return node.depth + heuristic(node.state)

    return classical_search_agent("AStar", priority, stop_at_optimal_goal)


def greedy_agent(heuristic):
    def priority(node):
        return heuristic(node.state)

    return classical_search_agent("Greedy", priority, stop_at_first_goal)
