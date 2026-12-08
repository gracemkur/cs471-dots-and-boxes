# analysis.py
# Extra experiments behind our slides and report. Saves CSVs to results/.
# Run AFTER (or without) evaluate.py:   python analysis.py      (about 4 minutes)
#
#   Part 1: alpha-beta vs plain minimax - boards searched at depths 1-4 (same answer?)
#   Part 2: search depth 1-5 vs greedy and vs cautious, 100 games each
#   Part 3: replay every game the depth-4 AI lost, at depths 5 and 6 (horizon effect)
import random
import statistics
import time

import minimax
from board import Board, TERRAIN_MAPS
from evaluate import GAMES, OPPONENTS, game_setup, play_game, run_all, save_csv

INF = float("inf")


def part1_pruning():
    print("\nPart 1: boards searched for the AI's first move (valley map, empty board)")
    rows = []
    for depth in [1, 2, 3, 4]:
        board = Board(TERRAIN_MAPS["valley"])
        board.turn = "A"
        row = {"depth": depth}
        for label, pruning in [("plain", False), ("alphabeta", True)]:
            minimax.nodes_searched = 0
            start = time.perf_counter()
            value, move = minimax.minimax(board, depth, -INF, INF, pruning)
            row[f"{label}_nodes"] = minimax.nodes_searched
            row[f"{label}_seconds"] = round(time.perf_counter() - start, 3)
            row[f"{label}_value"] = value
            row[f"{label}_move"] = " ".join(str(x) for x in move)
        row["same_answer"] = (row["plain_value"] == row["alphabeta_value"]
                              and row["plain_move"] == row["alphabeta_move"])
        saved = 1 - row["alphabeta_nodes"] / row["plain_nodes"]
        print(f"  depth {depth}: plain {row['plain_nodes']:>7,}  alpha-beta {row['alphabeta_nodes']:>5,}  "
              f"({saved:.1%} fewer)  same answer: {row['same_answer']}")
        rows.append(row)
    save_csv("pruning.csv", rows)


def part2_depth(states):
    print("\nPart 2: search depth vs greedy and cautious (100 games per depth)")
    rows = []
    for name, opponent in OPPONENTS[1:]:           # greedy and cautious
        for depth in [1, 2, 3, 4, 5]:
            # Start from the exact random state evaluate.py used for this opponent,
            # so the depth-4 row matches evaluate.py's results exactly.
            random.setstate(states[(name, 0)])
            margins = []
            wins = 0
            for i in range(GAMES):
                map_name, ai_starts = game_setup(i)
                board, _, _ = play_game(opponent, map_name, ai_starts, depth)
                margin = board.scores["A"] - board.scores["P"]
                margins.append(margin)
                wins += margin > 0
            ci = 1.96 * statistics.stdev(margins) / len(margins) ** 0.5
            row = {"opponent": name, "depth": depth, "wins": wins,
                   "avg_margin": round(statistics.mean(margins), 2), "ci95": round(ci, 2)}
            rows.append(row)
            print(f"  vs {name:<8} depth {depth}: {wins:>3}/100 wins, avg margin {row['avg_margin']:+6.2f} "
                  f"(+/-{ci:.2f})")
    save_csv("depth.csv", rows)
    timing_by_depth()


def timing_by_depth():
    # Average time for one AI move, measured on the same 20 positions for each depth.
    print("\n  Time per AI move (20 mid-game positions):")
    rows = []
    for depth in [1, 2, 3, 4, 5, 6]:
        total = 0.0
        for seed in range(20):
            rng = random.Random(seed)
            board = Board(TERRAIN_MAPS["valley"])
            for _ in range(rng.randint(0, 12)):    # 0 to 12 random lines already drawn
                board.make_move(rng.choice(board.available_moves()))
            board.turn = "A"
            start = time.perf_counter()
            minimax.ai_move(board, depth)
            total += time.perf_counter() - start
        ms = 1000 * total / 20
        rows.append({"depth": depth, "ms_per_move": round(ms, 2)})
        print(f"    depth {depth}: {ms:8.2f} ms")
    save_csv("timing.csv", rows)


def part3_losses(results, states):
    print("\nPart 3: replay every depth-4 loss at depths 5 and 6")
    rows = []
    for r in results:
        if r["result"] != "loss":
            continue
        opponent = dict(OPPONENTS)[r["opponent"]]
        row = {"opponent": r["opponent"], "game": r["game"], "map": r["map"],
               "ai_starts": r["ai_starts"], "depth4": f"{r['ai_score']} vs {r['opp_score']}",
               "ai_negative_depth4": r["ai_negative"]}
        for depth in [5, 6]:
            random.setstate(states[(r["opponent"], r["game"])])   # same opponent choices
            board, _, _ = play_game(opponent, r["map"], r["ai_starts"], depth)
            row[f"depth{depth}"] = f"{board.scores['A']} vs {board.scores['P']}"
            row[f"depth{depth}_result"] = ("win" if board.scores["A"] > board.scores["P"]
                                           else "loss" if board.scores["A"] < board.scores["P"] else "tie")
        rows.append(row)
        print(f"  {r['opponent']:<8} game {r['game']:>2} ({r['map']}, AI first: {r['ai_starts']}): "
              f"depth 4 {row['depth4']:>9} | depth 5 {row['depth5']:>9} {row['depth5_result']:<4} | "
              f"depth 6 {row['depth6']:>9} {row['depth6_result']}")
    flipped = sum(row["depth6_result"] == "win" for row in rows)
    print(f"  {flipped} of {len(rows)} depth-4 losses become wins at depth 6")
    save_csv("losses.csv", rows)


if __name__ == "__main__":
    results, states = run_all()       # replays evaluate.py's games (same seed, same results)
    part1_pruning()
    part2_depth(states)
    part3_losses(results, states)
