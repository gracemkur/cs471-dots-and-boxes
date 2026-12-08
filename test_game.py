# test_game.py
# Correctness checks for the game rules and the minimax AI.
# Run:  python test_game.py
# Each test sets up a small situation where we KNOW the right answer,
# then uses `assert` to check the code gets it. If an assert is wrong, Python stops with an error.
import random

from board import Board, TERRAIN_MAPS
from minimax import ai_move, minimax
from opponents import random_move, cautious_move


def test_completing_box_scores_and_gives_extra_turn():
    board = Board(TERRAIN_MAPS["valley"])
    # Draw 3 sides of the top-left box (worth 3) directly.
    board.h[0][0] = "P"     # top
    board.h[1][0] = "P"     # bottom
    board.v[0][0] = "P"     # left
    board.turn = "P"
    board.make_move(("v", 0, 1))            # right side finishes the box
    assert board.owner[0][0] == "P"         # player owns it
    assert board.scores["P"] == 3           # got its terrain value
    assert board.turn == "P"                # finishing a box = go again
    print("PASS: completing a box scores its value and gives an extra turn")


def test_turn_switches_when_no_box_completed():
    board = Board(TERRAIN_MAPS["valley"])
    board.turn = "P"
    board.make_move(("h", 0, 0))            # first line can't finish anything
    assert board.turn == "A"                # so it's the AI's turn now
    assert board.scores == {"A": 0, "P": 0}
    print("PASS: turn switches when no box is completed")


def test_negative_box_subtracts_points():
    board = Board(TERRAIN_MAPS["valley"])
    # Top-middle box is worth -2. Draw 3 sides.
    board.h[0][1] = "P"
    board.h[1][1] = "P"
    board.v[0][1] = "P"
    board.turn = "P"
    board.make_move(("v", 0, 2))
    assert board.scores["P"] == -2
    print("PASS: capturing negative terrain lowers your score")


def test_ai_takes_valuable_box():
    board = Board(TERRAIN_MAPS["valley"])
    # Center box is worth 8. Leave only its right side open.
    board.h[1][1] = "P"
    board.h[2][1] = "P"
    board.v[1][1] = "P"
    board.turn = "A"
    move = ai_move(board)
    assert move == ("v", 1, 2), f"AI chose {move}"   # the line that finishes the 8 box
    print("PASS: AI completes a high-value box when it can")


def test_ai_avoids_negative_box():
    board = Board(TERRAIN_MAPS["valley"])
    # Top-middle box is worth -2. Leave only its right side open.
    board.h[0][1] = "P"
    board.h[1][1] = "P"
    board.v[0][1] = "P"
    board.turn = "A"
    move = ai_move(board)
    assert move != ("v", 0, 2), "AI took the -2 box"  # taking it would lower the AI's score
    print("PASS: AI avoids completing a negative box when it has other options")


def test_search_handles_extra_turn():
    board = Board(TERRAIN_MAPS["valley"])
    # Two boxes are each one line from finished: top-left (3) and center (8).
    board.h[0][0] = board.h[1][0] = board.v[0][0] = "P"     # top-left box: right side open
    board.h[1][1] = board.h[2][1] = board.v[1][1] = "P"     # center box: right side open
    board.turn = "A"
    # Looking 2 moves ahead, the AI should see it can take BOTH boxes in a row
    # (the first capture gives it another turn): 3 + 8 = 11.
    # If the search wrongly assumed turns alternate, the opponent would take one of them.
    value, _ = minimax(board, 2, float("-inf"), float("inf"))
    assert value == 11, f"expected 11, got {value}"
    print("PASS: minimax gives the same player another move after a capture")


def test_alphabeta_matches_plain_minimax():
    # Alpha-beta should only skip work, never change the answer.
    # Check 20 random mid-game boards: same value AND same move with pruning on and off.
    for seed in range(20):
        random.seed(seed)
        board = Board(TERRAIN_MAPS["ridge"])
        for _ in range(random.randint(4, 16)):      # draw 4 to 16 random lines
            board.make_move(random_move(board))
        board.turn = "A"
        inf = float("inf")
        with_pruning = minimax(board, 3, -inf, inf, use_pruning=True)
        without_pruning = minimax(board, 3, -inf, inf, use_pruning=False)
        assert with_pruning == without_pruning, f"seed {seed}: {with_pruning} vs {without_pruning}"
    print("PASS: alpha-beta gives the same value and move as plain minimax (20 boards)")


def test_cautious_does_not_give_away_box():
    board = Board(TERRAIN_MAPS["valley"])
    # Center box (8) has 2 sides. Drawing either remaining side would hand it over.
    board.h[1][1] = "P"
    board.h[2][1] = "P"
    board.turn = "P"
    for seed in range(20):                          # it picks randomly among ties, so try many times
        random.seed(seed)
        move = cautious_move(board)
        assert move not in [("v", 1, 1), ("v", 1, 2)], f"gave away the 8 box with {move}"
    print("PASS: cautious baseline never draws the 3rd side of a valuable box")


if __name__ == "__main__":
    test_completing_box_scores_and_gives_extra_turn()
    test_turn_switches_when_no_box_completed()
    test_negative_box_subtracts_points()
    test_ai_takes_valuable_box()
    test_ai_avoids_negative_box()
    test_search_handles_extra_turn()
    test_alphabeta_matches_plain_minimax()
    test_cautious_does_not_give_away_box()
    print("\nAll tests passed.")
