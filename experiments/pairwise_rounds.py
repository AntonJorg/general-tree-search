from collections import defaultdict


def parse_results(lines):
    """Parse pairwise output lines into (game, max_agent, min_agent, utility, rep).

    Lines without a repetition field (older output) are numbered in file order.
    """
    seen = defaultdict(int)
    results = []
    for line in lines:
        fields = line.split()
        if not fields:
            continue
        game, a1, a2, u = fields[:4]
        seen[game, a1, a2] += 1
        rep = int(fields[4]) if len(fields) > 4 else seen[game, a1, a2]
        results.append((game, a1, a2, float(u), rep))
    return results


def complete_rounds(results):
    """Keep only repetitions that every (game, max_agent, min_agent) combination has played."""
    games = {r[0] for r in results}
    agents = {a for r in results for a in r[1:3]}
    combos = {(g, a1, a2) for g in games for a1 in agents for a2 in agents}
    by_rep = defaultdict(set)
    for r in results:
        by_rep[r[4]].add(r[:3])
    complete = {rep for rep, played in by_rep.items() if played == combos}
    return [r for r in results if r[4] in complete], sorted(complete), len(combos)
