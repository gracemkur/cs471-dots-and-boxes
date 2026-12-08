# evaluate.py
# Plays many games of AI vs. random and AI vs. greedy.
# Writes every game to results.csv, then prints summary metrics.
# Run:  python evaluate.py
import csv
import random
import statistics
import time

from board import Board, TERRAIN_MAPS
from minimax import ai_move
from opponents import random_move, greedy_move

GAMES = 100     # games per opponent
DEPTH = 4       # how many moves ahead the AI looks
SEED = 471      # fixed random seed so every run gives the same results
CSV_PATH = "results.csv"


def negative_points(board, side):
    # Total negative terrain this side ended up owning (e.g. -6).
    total = 0
    for r in range(board.rows):
        for c in range(board.cols):
            if board.owner[r][c] == side and board.values[r][c] < 0:
                total += board.values[r][c]
    return total


def box_count(board, side):
    return sum(row.count(side) for row in board.owner)


def play_game(opponent, map_name, ai_starts, depth=DEPTH):
    # Play one full game and return a record of what happened.
    board = Board(TERRAIN_MAPS[map_name])
    board.turn = "A" if ai_starts else "P"
    while not board.is_over():
        if board.turn == "A":
            move = ai_move(board, depth)
        else:
            move = opponent(board)
        board.make_move(move)
    diff = board.scores["A"] - board.scores["P"]
    return {
        "opponent": opponent.__name__.replace("_move", ""),
        "map": map_name,
        "ai_starts": int(ai_starts),
        "ai_score": board.scores["A"],
        "opp_score": board.scores["P"],
        "diff": diff,
        "result": "win" if diff > 0 else ("loss" if diff < 0 else "tie"),
        "ai_boxes": box_count(board, "A"),
        "opp_boxes": box_count(board, "P"),
        "ai_negative": negative_points(board, "A"),
        "opp_negative": negative_points(board, "P"),
    }


def run(opponent, games=GAMES):
    names = list(TERRAIN_MAPS)
    records = []
    for i in range(games):
        map_name = names[(i // 2) % len(names)]      # rotate through the maps
        records.append(play_game(opponent, map_name, ai_starts=(i % 2 == 0)))  # alternate starts

    wins = sum(r["result"] == "win" for r in records)
    losses = sum(r["result"] == "loss" for r in records)
    ties = sum(r["result"] == "tie" for r in records)
    diffs = [r["diff"] for r in records]
    print(f"AI vs {records[0]['opponent']}: {wins} wins, {losses} losses, {ties} ties"
          f" | win rate {wins / games:.0%}"
          f" | avg score difference {statistics.mean(diffs):+.2f}"
          f" (median {statistics.median(diffs):+.1f}, stdev {statistics.stdev(diffs):.2f})")
    return records


if __name__ == "__main__":
    random.seed(SEED)
    started = time.time()
    all_records = run(random_move) + run(greedy_move)
    with open(CSV_PATH, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(all_records[0].keys()))
        writer.writeheader()
        writer.writerows(all_records)
    print(f"\nWrote {len(all_records)} game records to {CSV_PATH} in {time.time() - started:.1f}s")
