# evaluate.py
# Main experiment: the AI (depth 4) plays 100 games against each of three baselines.
# Saves every game to results/games.csv and prints the summary used in our slides and report.
# Run:  python evaluate.py      (about 30 seconds)
#
# Controls (the same for every opponent):
#   - random seed 471 is set once at the start, so every run gives identical games
#   - the AI moves first in half the games and second in the other half
#   - half the games are on the "valley" map and half on "ridge"
import csv
import os
import random
import statistics

from board import Board, TERRAIN_MAPS
from minimax import ai_move
from opponents import random_move, greedy_move, cautious_move

SEED = 471
GAMES = 100          # games per opponent
DEPTH = 4            # how many moves ahead the AI looks
OPPONENTS = [("random", random_move), ("greedy", greedy_move), ("cautious", cautious_move)]
MAP_NAMES = list(TERRAIN_MAPS)       # ["valley", "ridge"]
RESULTS_DIR = "results"


def game_setup(i):
    # Conditions for game number i: the map changes every 2 games, who starts alternates.
    map_name = MAP_NAMES[(i // 2) % len(MAP_NAMES)]
    ai_starts = (i % 2 == 0)
    return map_name, ai_starts


def play_game(opponent, map_name, ai_starts, depth=DEPTH):
    # Plays one game and returns the final board plus two tactical counts:
    #   neg_runs      = AI turns (including extra turns) in which it captured a negative box
    #   neg_runs_gain = how many of those turns still gained points overall
    board = Board(TERRAIN_MAPS[map_name])
    board.turn = "A" if ai_starts else "P"
    neg_runs = 0
    neg_runs_gain = 0
    run = []                                  # values the AI captured during its current turn

    while not board.is_over():
        mover = board.turn
        owned_before = [row[:] for row in board.owner]
        if mover == "A":
            move = ai_move(board, depth)
        else:
            move = opponent(board)
        board.make_move(move)

        if mover == "A":
            # Add any boxes the AI just captured to this turn's list.
            for r in range(board.rows):
                for c in range(board.cols):
                    if owned_before[r][c] is None and board.owner[r][c] == "A":
                        run.append(board.values[r][c])
            # The AI's turn is over when the turn passes or the game ends.
            if board.turn != "A" or board.is_over():
                if any(v < 0 for v in run):
                    neg_runs += 1
                    if sum(run) > 0:
                        neg_runs_gain += 1
                run = []

    return board, neg_runs, neg_runs_gain


def game_row(name, i, map_name, ai_starts, board, neg_runs, neg_runs_gain):
    # One row of results/games.csv.
    diff = board.scores["A"] - board.scores["P"]
    ai_boxes = sum(row.count("A") for row in board.owner)
    ai_neg = opp_neg = 0
    for r in range(board.rows):
        for c in range(board.cols):
            v = board.values[r][c]
            if v < 0 and board.owner[r][c] == "A":
                ai_neg += v
            elif v < 0 and board.owner[r][c] == "P":
                opp_neg += v
    return {
        "opponent": name, "game": i, "map": map_name, "ai_starts": ai_starts,
        "ai_score": board.scores["A"], "opp_score": board.scores["P"], "margin": diff,
        "result": "win" if diff > 0 else ("loss" if diff < 0 else "tie"),
        "ai_boxes": ai_boxes, "opp_boxes": 9 - ai_boxes,
        "ai_negative": ai_neg, "opp_negative": opp_neg,
        "neg_runs": neg_runs, "neg_runs_gain": neg_runs_gain,
    }


def run_all():
    # Plays every game. Also remembers the random-number state before each game,
    # so analysis.py can replay any single game exactly.
    random.seed(SEED)
    rows = []
    states = {}
    for name, opponent in OPPONENTS:
        for i in range(GAMES):
            map_name, ai_starts = game_setup(i)
            states[(name, i)] = random.getstate()
            board, neg_runs, neg_runs_gain = play_game(opponent, map_name, ai_starts)
            rows.append(game_row(name, i, map_name, ai_starts, board, neg_runs, neg_runs_gain))
    return rows, states


def mean_ci(values):
    # Mean and 95% confidence interval half-width (1.96 x standard error).
    m = statistics.mean(values)
    ci = 1.96 * statistics.stdev(values) / len(values) ** 0.5
    return m, ci


def summarize(rows):
    for name, _ in OPPONENTS:
        group = [r for r in rows if r["opponent"] == name]
        wins = sum(r["result"] == "win" for r in group)
        losses = sum(r["result"] == "loss" for r in group)
        m, ci = mean_ci([r["margin"] for r in group])
        print(f"\nAI vs {name}: {wins}/{len(group)} wins, {losses} losses | "
              f"avg margin {m:+.2f} (95% CI +/-{ci:.2f})")
        first = statistics.mean(r["margin"] for r in group if r["ai_starts"])
        second = statistics.mean(r["margin"] for r in group if not r["ai_starts"])
        print(f"  margin when AI moves first {first:+.2f}, second {second:+.2f}")
        for map_name in MAP_NAMES:
            m_map = statistics.mean(r["margin"] for r in group if r["map"] == map_name)
            print(f"  margin on {map_name}: {m_map:+.2f}")
        print(f"  boxes owned: AI {statistics.mean(r['ai_boxes'] for r in group):.2f}, "
              f"{name} {statistics.mean(r['opp_boxes'] for r in group):.2f}")
        print(f"  negative terrain held: AI {statistics.mean(r['ai_negative'] for r in group):+.2f}, "
              f"{name} {statistics.mean(r['opp_negative'] for r in group):+.2f}")
        runs = sum(r["neg_runs"] for r in group)
        gain = sum(r["neg_runs_gain"] for r in group)
        print(f"  AI turns that took a negative box: {runs}, still net positive that turn: {gain}")


def save_csv(filename, rows):
    os.makedirs(RESULTS_DIR, exist_ok=True)
    path = os.path.join(RESULTS_DIR, filename)
    with open(path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    print(f"\nsaved {path}")


if __name__ == "__main__":
    rows, _ = run_all()
    summarize(rows)
    save_csv("games.csv", rows)
