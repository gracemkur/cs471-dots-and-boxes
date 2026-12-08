# opponents.py
# Simple baseline opponents to test the AI against.
import random


def random_move(board):
    # Pick any legal line at random.
    return random.choice(board.available_moves())


def greedy_move(board):
    # Pick the move that gives the most points RIGHT NOW (no looking ahead).
    me = board.turn
    best_gain = None
    best_moves = []
    for move in board.available_moves():
        child = board.copy()
        child.make_move(move)
        gain = child.scores[me] - board.scores[me]   # points earned by this one move
        if best_gain is None or gain > best_gain:
            best_gain = gain
            best_moves = [move]
        elif gain == best_gain:
            best_moves.append(move)
    # Break ties randomly so the greedy player isn't predictable.
    return random.choice(best_moves)


def cautious_move(board):
    # A smarter hand-coded strategy (the strongest baseline).
    # It scores each move with two simple rules, then picks the highest score:
    #   Rule 1: + points the move earns right now (like greedy)
    #   Rule 2: - value of any good box it leaves with 3 sides on the opponent's turn
    #           (drawing a 3rd side hands that box to the opponent)
    # It still only looks ONE move ahead. That is the difference from minimax.
    me = board.turn
    best_score = None
    best_moves = []
    for move in board.available_moves():
        child = board.copy()
        child.make_move(move)
        score = child.scores[me] - board.scores[me]          # Rule 1
        if child.turn != me:                                 # the turn passed to the opponent
            for r in range(board.rows):
                for c in range(board.cols):
                    open_box = child.owner[r][c] is None
                    if open_box and child.count_sides(r, c) == 3 and board.values[r][c] > 0:
                        score -= board.values[r][c]          # Rule 2
        if best_score is None or score > best_score:
            best_score = score
            best_moves = [move]
        elif score == best_score:
            best_moves.append(move)
    return random.choice(best_moves)
