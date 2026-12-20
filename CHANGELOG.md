# Changelog

> **Status (2026-11-29).** Issue IDs refer to the review notes (C = code, P = paper).
> - **Fixed in code:** C1 (agent search), C2, C3 (Clobber mobility), C4 (OpenSpiel perspective), C5 (backpropagation from parent(m)), C6 (retries instead of the history hack), C9 (seeds, job specs), C10 (cleanup, except the README). Classical BFS/DFS/A*/greedy agents and an explicit default value d were also added.
> - **Fixed in paper:** C1, C4, C5, C9 text; P1 (via C5). A proposed classical-search passage awaits approval in the supplement (blue block).
> - **Results are stale:** every experiment must be rerun on the fixed code before the tables and figures can be trusted. C7 (confidence intervals) and C8 (hard-coded Fig. 5 numbers) wait for the rerun.
> - **Open, needs decisions:** the P4 novelty claim (BF_UCT ≈ UCTMAX_H, see below); the "too complex" argument in the game selection; the C5 formalism; P2, P3, P5–P12; README update.

Material changes to the paper/supplement content and to the code, newest first. Each entry corresponds to one commit (or one commit per repo, if a change touches both). Rebuilt PDFs, comment cleanups and similar housekeeping are not logged.

Entry format:

```
## YYYY-MM-DD: <short title> (<issue ID from notes/, if any>)
- **Repo(s):** paper `<hash>` / code `<hash>`
- **What:** what changed
- **Why:** the problem it fixes
- **Effect:** consequences, e.g. results that need rerunning or paper text to update
```

<!-- entries below -->

## 2026-12-20: Oware games at the length limit are draws (C6)
- **Repo(s):** code `bd09969`
- **What:** `PySpielState` treats a state at `max_game_length` that OpenSpiel doesn't consider terminal as a terminal draw: utility 0.5, no applicable actions. New test in `tests/test_history_cutoff.py` builds an Oware game that reaches 1000 moves by avoiding captures.
- **Why:** the C6 entry's claim that every game is already over by its maximum length is wrong for Oware. There, a game can reach 1000 moves with `is_terminal()` false and legal actions left, but OpenSpiel then refuses every move with a `SpielError`. Random games never get that long, so the C6 check missed it. In the rerun started 2026-12-20, a BF_SUM vs BF_SUM Oware game crashed this way when its search expanded past move 1000. This is the Oware crash the old cutoff was added for. Unlike the old cutoff, the fix leaves states that OpenSpiel considers terminal alone, so last-move wins keep their result.
- **Effect:** only games whose play or search reaches move 1000 change, which in practice means Oware. The rerun started 2026-12-20 runs the old code: an Oware game that crashed there was retried with a new seed, which slightly biases Oware against long, looping games. Those games have to be replayed with the fixed code once the run has finished.

## 2026-12-20: Pairwise output records the repetition; analysis uses complete rounds
- **Repo(s):** code `6f2e23a`
- **What:**
  - **Output:** each line of `experiment_pairwise.py` output gains a fifth field, the repetition number.
  - **Resuming:** `--continue_from` plays exactly the missing (game, Max agent, Min agent, repetition) entries.
  - **Analysis:** `process_pairwise.py` by default keeps only rounds completed by every game × Max agent × Min agent combination, and reports how many it used. `--all-rounds` keeps everything. Old 4-field output is still read, numbered in file order.
  - **Tests:** new `tests/test_pairwise_rounds.py`.
- **Why:** with 8 parallel workers, a snapshot of a running experiment usually ends in a partly finished round, which would unbalance the tournament. Previously, `--continue_from` also replayed a game skipped after failed retries under the wrong repetition number and seed.
- **Effect:** none on results from a run that finishes cleanly. Partial output can now be analysed after any number of finished rounds.

## 2026-12-20: Pairwise games played in rounds
- **Repo(s):** code `ee92c3f`
- **What:** `experiment_pairwise.py` now schedules games repetition by repetition: every (Max agent, Min agent, game) combination plays its k-th game before any plays its (k+1)-th. `--continue_from` fills gaps the same way.
- **Why:** previously each agent pair played all its games before the next pair started, so partial output covered only some pairs and couldn't be analysed.
- **Effect:** after k rounds (8 × 8 × 8 = 512 games each), the partial output is a balanced tournament with k games per pair and game. Seeds depend only on each game's identity, so results don't depend on the order.

## 2026-11-29: Prior work on BF Minimax w/ UCB added to the bibliography (P4)
- **Repo(s):** paper `3521e46`
- **What:** `references.bib` gains `ramanujan2011trade` (Ramanujan & Selman, "Trade-offs in sampling-based adversarial planning", ICAPS 2011) and `lanctot2014monte` (Lanctot, Winands, Pepels & Sturtevant, "Monte Carlo tree search with heuristic evaluations using implicit minimax backups", IEEE CIG 2014). The text doesn't cite them yet.
- **Why (the situation):**
  - **It's essentially UCTMAX_H.** Both PDFs were read and checked. The paper presents "best-first Minimax with UCB selection" (BF_UCT) as a **novel** hybrid in the abstract, the contributions ("Discovery"), the results and the conclusion. But it is essentially Ramanujan & Selman's **UCTMAX_H**: UCB selection, heuristic evaluation of the new leaf instead of playouts, minimax backups, one node added per iteration. The only differences are details: how a partially expanded node is updated, and the exploration constant.
  - **Mancala parallel.** Ramanujan & Selman found UCTMAX_H stronger than both UCT and alpha-beta in Mancala. Our BF_UCT did best in Oware, also a mancala game.
  - **Lanctot et al.'s implicit minimax backups** mixes playout averages with a backed-up heuristic minimax value in UCB. At full weight on the minimax value it comes close to BF_UCT. It also cites Ramanujan & Selman for the same idea and uses Breakthrough and Lines of Action, both in our benchmark.
  - **Possibly also Baier & Winands.** They're already cited (JAIR 2018) and may cover these hybrids too; not yet checked.
- **Effect:** the novelty claim must be withdrawn or reframed, and the two papers cited. A possible reframing: GTS's systematic exploration *rediscovered* a known strong hybrid, and it came out strongest in a mancala game, as in the original work. That supports the framework's usefulness. Pending a decision with Thomas, together with the rerun results.

## 2026-11-29: Proposed supplement passage on classical search in GTS
- **Repo(s):** paper `7320572`
- **What:** in the supplement's "Reducing Search to Adversarial Search" section, a blue block labelled "PROPOSED REPLACEMENT" is inserted right after the passage it should replace ("More specifically, one can let the set of values be…" to "…update function used for the backpropagate step."). The old passage is kept for comparison. The new text describes:
  - the values v(n) = (p_loc, p, c)
  - the shared update and principal-variation Choose
  - the root default d = (−∞, −∞, ∞)
  - the priority for each algorithm (BFS: depth; DFS: −depth with a depth limit; greedy: h; A*: g + h)
  - the stopping rules (first goal; A*: c(n₀) ≤ p(n₀))
  - the link to Def. 7's generality
- **Why:** the old claim that BFS and DFS back up only the minimax value doesn't hold for GTS, whose select step descends from the root. The new text matches `components/classical.py`.
- **Effect:** pending a decision with Thomas. Once accepted, delete the old passage and the markers.

## 2026-11-29: Explicit default value d, as in Algorithm 1
- **Repo(s):** code `dcee5c8`
- **What:**
  - **Core:** `AgentDefinition` requires `default_value` (the paper's d). `search()` gives it to the root (v(n₀) = d), and `single_expand` gives it to every new node (v(m) = d, Def. 4). `Node` takes `values` explicitly instead of starting from `defaultdict(float)`, and its unused `keys` argument is gone.
  - **Paper agents and examples:** they share `components/values.py: DEFAULT_VALUE`: `None` for the undefined minimax value *, zeros for MCTS's (0, 0, 0).
  - **Classical search:** uses (p_loc, p, c) = (−∞, −∞, ∞) and no longer needs `.get()` fallbacks.
- **Why:** the code had no counterpart to d. Every agent implicitly used "0 for every key", and the classical root default was spread across `.get()` calls, where a single `[]` read would have stopped A* immediately.
- **Effect:** no change in behaviour (all tests pass). The paper's Section 4 description of an algorithm omits (V, d); recorded as P12 in `notes/`.

## 2026-11-29: Classical search: algorithms differ only in Evaluate (and stopping rule)
- **Repo(s):** code `943df05`
- **What:**
  - **Values:** `Evaluate` now stores each node's own priority (p_loc), and `Update` only takes minimums of p (best open priority) and c (cheapest goal), the same for all four algorithms. `Choose` is principal variation, i.e. the child with the lowest p, as in Best-First Minimax. The root's default value is (p_loc, p, c) = (−∞, −∞, ∞).
  - **Stopping:** BFS now stops at the first goal found.
  - **Components per algorithm:**

    | | Evaluate's priority | Stopping rule |
    |---|---|---|
    | BFS | depth | first goal |
    | DFS | −depth, with a depth limit | first goal |
    | Greedy | h | first goal |
    | A* | g + h | optimal (c ≤ p) |
- **Why:** this makes the "classical search is a special case of GTS" claim precise in component terms. Only A* needs the stronger rule: with unit step costs, the first goal BFS generates is already a shallowest one.
- **Effect:** tests unchanged and passing. BFS on the default grid drops from 314 to 272 iterations. The draft text for the supplement should describe this form (pending).

## 2026-11-29: BFS, DFS, A* and greedy best-first search as GTS agents (C10)
- **Repo(s):** code `abfdeba`
- **What:**
  - **Module:** new `components/classical.py` turns search problems into Max-only games (a goal is a terminal state with utility 1). `Update` passes two things up the tree: the best priority of an open node in each subtree, and the cheapest goal found there. The agents differ only in the priority: BFS uses depth, DFS uses −depth with a depth limit, A* uses g + h, and greedy uses h. BFS and A* stop when no open node can beat the best goal found, so their solutions are optimal.
  - **Example:** `examples/gridworld_search.py` replaces the broken `gridworld_bfs.py`.
  - **Tests:** new `tests/test_classical_search.py`.
- **Why:** the README's claim that GTS covers classical search had no working code behind it. The old example's search never reached the goal.
- **Effect:**
  - **Tests:** BFS and A* match an independent shortest-path computation on the default grid and on 15 random grids. DFS stays within its depth limit. On the default grid, A* needs 25 iterations and BFS 314.
  - **Greedy:** it's implemented but loops forever on grids with cycles, as greedy tree search does; that's why the example leaves it out.
  - **Paper:** the supplement's claim that BFS and DFS back up only the minimax value is inaccurate for GTS (a draft fix is pending).

## 2026-11-29: budget_termination counts GTS iterations (C10)
- **Repo(s):** code `8c62a85`
- **What:** `TreeSearchAgent.search` now updates `search_stats["iterations"]` on every iteration, and `budget_termination(n)` stops after `n` iterations. The test fixture `budget_agent` now uses it. New test: `tests/test_control.py`.
- **Why:** `budget_termination` read `search_stats["expansions"]`, which was never set, so a budget-limited search never stopped.
- **Effect:** none on the paper's experiments, which use CPU-time budgets. Iteration-budget searches (tests, examples) now work.

## 2026-11-29: Mobility as the Clobber heuristic (C3)
- **Repo(s):** code `7a341b1`
- **What:** `static_evaluation_clobber` now scores the difference in **movable stones**, i.e. stones with an orthogonally adjacent opponent stone (new helper `movable_stones`). New `tests/test_clobber_mobility.py` checks the count against OpenSpiel's legal moves, and checks that the evaluation is no longer fixed by whose turn it is. The C2 test's reference evaluation is updated to match.
- **Why:** every Clobber move captures exactly one stone, so the material difference only depended on whose turn it was: the old heuristic returned 0.5 with Max to move and 0.73 with Min to move, in every position. Eval-based agents were effectively searching without a heuristic, guided only by search depth and expansion order. A raw count of legal moves wouldn't work either, because each adjacent pair of opposing stones gives one move to each side.
- **Effect:** the Clobber results change for BFMM, BF_UCT, BF_SUM and MC_EV; rerun needed. The supplement's Clobber caption, which interprets BF_SUM's result, has to be revisited with the new data. No paper text describes the heuristics, so no other paper change.

## 2026-11-29: Implementation and hardware in the main paper (C9)
- **Repo(s):** paper `bac2f97`
- **What:** one sentence in the Experiments section: Python 3.13, identical tree and state code for all agents, 1 second of CPU time per move, run on "a university HPC cluster". The details stay in the supplement.
- **Why:** a reviewer criticised that language and hardware weren't stated in the main paper (meeting 2026-10-29). DTU isn't named, to keep the submission anonymous; it can be added in the camera-ready version.
- **Effect:** none on results.

## 2026-11-29: Supplement states the reproducibility details (C9)
- **Repo(s):** paper `29d7e6d`
- **What:** the supplement's "Implementation and Execution" section now states:
  - the budget is 1 second of **CPU time** per move
  - the UCB exploration constant: C = √2 on [0,1] utilities, which is C = 2√2 on the main paper's [−1,1] scale; the same constant is used in H-UCB
  - every game is seeded, but runs are only statistically reproducible under a CPU-time budget
  - the processor name, corrected to Xeon E5-2660 v3
  - that the agent search uses one core per game
- **Why:** these details were missing or didn't match the scripts.
- **Effect:** none on results.

## 2026-11-29: Align HPC job settings and Python version (C9)
- **Repo(s):** code `361e5fb`
- **What:** both LSF jobs request 1 GB per core (2 GB kill limit); the agent search requests 8 cores instead of 9. `requires-python` is now `>=3.13`, and the cp312 wheels are gone from `uv.lock`.
- **Why:** the job scripts and the Python version should match what the supplement reports.
- **Effect:** none on results.

## 2026-11-29: Seed every game (C9)
- **Repo(s):** code `b32d8a1`
- **What:** `--seed` (default 0) in both experiment scripts. Each game seeds Python's `random` from the base seed, the game's identity (pairwise: game, agents, repetition; agent search: game, iteration) and the retry attempt. Output formats are unchanged. New `tests/test_seeding.py` checks that `random` is the only source of randomness.
- **Why:** nothing was seeded, so not even iteration-budget runs could be reproduced.
- **Effect:** with CPU-time budgets, runs are only statistically reproducible, because iterations per move depend on the machine. With iteration budgets they're exact.

## 2026-11-29: Agent search ranks agents over both sides (C1)
- **Repo(s):** paper `87e3caf` / code `ae27adf`
- **What:**
  - **Code:** H-UCB moves to `experiments/hucb.py` (`agent_search`). The selected agent now alternates between Max and Min and is rewarded with its own utility. Output lines gain a fifth field, the selected agent, and `process_agent_search.py` counts that field instead of the Max agent.
  - **Tests:** new tests in `tests/test_agent_search.py` use fake games.
  - **Paper:** the H-UCB description in the main paper and the supplement is updated to match.
- **Why:** the search selected and rewarded agents only as Max, so it ranked agents by first-player strength, while the pairwise ranking it is compared against now covers both sides.
- **Effect:** the agent search must be rerun. Old output (4 fields) can't be read by the new `process_agent_search.py`.

## 2026-11-29: Score agents over their games as both Max and Min (C1)
- **Repo(s):** code `924c96d`
- **What:** `process_pairwise.py` gets `agent_scores()`, which averages each agent's utility against each opponent over both sides, excluding self-play. It's used for the per-game table columns, the Total column and the bar charts.
- **Why:** scores averaged each agent's utility as Max only and dropped its 50 games per pair as Min, contradicting the paper's description. The first-player advantage differs a lot between games (e.g. Lines of Action vs Connect Four), so this skewed the results.
- **Effect:** the C1 scoring tests pass. All of Table 1 changes, and with it the ★ marks and the claims based on them. The C8 hard-coded Fig. 5 numbers are still open.

## 2026-11-29: Evaluate states from Max's observation (C2)
- **Repo(s):** code `8fa5119`
- **What:** `static_evaluation` now always reads `observation_tensor(0)` (Max's view). The plane indices are corrected for Connect Four, Pentago and Clobber, and Y no longer picks planes by `moves % 2`. The Checkers indices already matched Max's view. Breakthrough, Lines of Action and Oware were unaffected, because their observation is the same for both players.
- **Why:** OpenSpiel's observation is player-relative in several games, but the heuristics assumed fixed Max/Min planes. Connect Four and Pentago were evaluated inverted whenever Max was to move, and Checkers whenever Min was to move.
- **Effect:** all C2 tests pass. Results change for the Eval-based agents (BFMM, BF_UCT, BF_SUM, MC_EV) in Connect Four, Pentago and Checkers, so a rerun is needed. No paper change, since the heuristics aren't described there. C3 (the Clobber heuristic carries no information) is still open.

## 2026-11-29: Game-selection criteria and Checkers turn order in the paper (C4)
- **Repo(s):** paper `9082e86`
- **What:**
  - **Main paper (Experiments section):** the sentence "these are all … games with alternating Max and Min players and a single terminal outcome" is replaced by the actual selection criteria: a range of complexity, leaving out games that are too complex (e.g. Chess, Go), too simple (e.g. Tic-Tac-Toe, Nim), or close variants of included games (e.g. Hex vs Y). It carries an `\anton{}` note asking whether to keep the "too complex" argument.
  - **Supplement:** the alternation criterion is replaced by the same rationale in more detail, plus a note that GTS's player function ρ(s) allows consecutive moves. The Checkers description now says that multi-jumps break strict alternation.
- **Why:** the old claim was false twice over. OpenSpiel has 16 strictly alternating games of this type, of which only 7 were used, and Checkers doesn't alternate strictly. The C4 code fix makes Checkers valid without needing alternation.
- **Effect:** Thomas's `\tobo` note on "single terminal outcome" is resolved (removed). The phrase meant that utility is only given in terminal states (no intermediate rewards); the new wording says "a single outcome at the end of play". The examples given for each exclusion reason still need confirming.

## 2026-11-29: Use the player to move instead of move parity (C4)
- **Repo(s):** code `df30ed5`
- **What:** `GameState` has a new attribute `player` (0 = Max, 1 = Min). `PySpielState` takes it from `current_player()`, and the hand-written games use `moves % 2`, or 0 for the single-player GridWorld. `Node.is_max_node` and both experiment scripts now use it.
- **Why:** in OpenSpiel Checkers a multi-jump is several consecutive actions by the same player. With `moves % 2`, the agents swapped sides after a multi-jump, and Max/Min nodes in the search tree were mislabelled, which affected UCB, PV, Upd_MM and move extraction.
- **Effect:** the C4 test passes for all 8 games. Only the Checkers results change (the other 7 games strictly alternate); rerun needed. The paper text claims all games alternate, so it needs updating (pending).

## 2026-11-29: Retry crashing games in experiment scripts
- **Repo(s):** code `6eb9191`
- **What:** new `experiments/retry.py` (`run_with_retries`), used by `experiment_pairwise.py` and `experiment_agent_search.py`, with a new option `--max-attempts` (default 5). Every failed attempt logs a traceback to stderr. If all attempts fail:
  - **pairwise:** the game is left out of the output, and rerunning with `--continue_from` plays it again
  - **agent search:** that iteration is skipped and the bandit statistics are left unchanged
- **Why:** after C6, OpenSpiel errors now surface. A single crashing game must not stop a long HPC run or lose the data already collected.
- **Effect:** none on results. A process that dies outright (e.g. a segfault in a pool worker) is not covered.

## 2026-11-29: Remove the max-history cutoff (C6)
- **Repo(s):** code `3af6d25`
- **What:** `PySpielState` no longer marks states at `max_history_length()` as 0.5 draws. Whether a game is over, and its result, now come only from OpenSpiel.
- **Why:** the cutoff ran before `is_terminal()`, so a game won on its last possible move was scored as a draw: about 7% of random Y games, some in Pentago, and possibly Connect Four. Y can't end in a draw, yet the old data had 66 Y draws. Tested in OpenSpiel: every game is already over by its maximum length (Lines of Action is drawn at move 1000), so the cutoff never caught an unfinished game. Its original purpose was an unexplained Oware crash (Dec 2025).
- **Effect:** the C6 tests pass. Y results change, and Pentago and Connect Four results may too. The search itself is also affected (rollouts and terminal values), so a rerun is needed. No paper change.

## 2026-11-29: Backpropagate from parent(m) (C5, also resolves P1)
- **Repo(s):** paper `9e3de06` / code `a15173e`
- **What:** GTS now backpropagates from `parent(m)` instead of `n`: Algorithm 1, the Section 4 description of the main loop, Fig. 2 step 5 and Fig. 3 step 5 in the paper; `TreeSearchAgent.search` in the code. When `m` is a new child of `n`, nothing changes. When `m = n` (a terminal node), `n` is no longer passed through Update.
- **Why:** in the terminal case, Evaluate and Upd_MCTS both incremented `c(n)`. That contradicts the paper's definition of `c` as the number of rollouts in the subtree, and pushes a terminal win's value toward u/2. Example: MCTS failed to play a win in one in Connect Four. The same applied to the code's counts for the BF agents. It also avoided applying Upd_MM to a childless terminal node, where `max ∅` is undefined (P1).
- **Effect:** all C5 regression tests pass. Every experiment result involving MCTS, MC_PV, MC_EV, BF_SUM or BF_UCT changes, so a rerun is needed; better to do it after the other fixes.
