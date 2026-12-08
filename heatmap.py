# heatmap.py
# Draws the board with every undrawn line colored by its minimax value, so you can
# SEE why the AI picks the move it does.
#
# Value of a line = the score difference (AI - opponent) the AI can force if it draws
# that line now, looking `depth` moves ahead. Green = good for the AI, red = bad.
#
# Run:  python heatmap.py                       (opens a window, saves nothing)
#       python heatmap.py ridge --depth 4 --lines 12 --seed 3
# Needs: pip install matplotlib
import argparse
import random

import os

import matplotlib.pyplot as plt
from matplotlib.colors import TwoSlopeNorm
from matplotlib.cm import ScalarMappable

from board import Board, TERRAIN_MAPS
from minimax import minimax


def move_values(board, depth):
    # Minimax value of each legal move, using a full alpha-beta window so every
    # value is exact (not just a bound). Only meaningful when it is the AI's turn.
    values = {}
    for move in board.available_moves():
        child = board.copy()
        child.make_move(move)
        value, _ = minimax(child, depth - 1, float("-inf"), float("inf"))
        values[move] = value
    return values


def make_position(values, n_lines, seed):
    # Play random lines until n_lines are drawn, then hand the turn to the AI.
    rng = random.Random(seed)
    board = Board(values)
    board.turn = "A"
    for _ in range(n_lines):
        if board.is_over():
            break
        board.make_move(rng.choice(board.available_moves()))
    board.turn = "A"
    return board


def segment(move):
    # Endpoints of a line in plot coordinates (x = column, y = -row so row 0 is on top).
    kind, r, c = move
    if kind == "h":
        return (c, c + 1), (-r, -r)
    return (c, c), (-r, -(r + 1))


def draw(board, vals, depth, title, path=None):
    fig, ax = plt.subplots(figsize=(7.5, 7))
    cmap = plt.get_cmap("RdYlGn")
    lim = max(1, max(abs(v) for v in vals.values()))
    norm = TwoSlopeNorm(vmin=-lim, vcenter=0, vmax=lim)

    # Box terrain values (and owner shading for boxes already claimed).
    for r in range(board.rows):
        for c in range(board.cols):
            owner = board.owner[r][c]
            if owner:
                ax.add_patch(plt.Rectangle((c, -r - 1), 1, 1,
                             color="#cfe3f7" if owner == "A" else "#f7e3cf", zorder=0))
            label = f"{board.values[r][c]:+d}"
            ax.text(c + 0.5, -r - 0.5, label, ha="center", va="center", fontsize=20,
                    color="#2a7a2a" if board.values[r][c] > 0 else "#b02a2a", alpha=0.5, zorder=1)
            if owner:
                ax.text(c + 0.5, -r - 0.8, f"({owner})", ha="center", va="center",
                        fontsize=10, color="#444", zorder=1)

    # Lines already drawn: black for the AI, dark gray for the opponent.
    for r in range(board.rows + 1):
        for c in range(board.cols):
            if board.h[r][c]:
                xs, ys = segment(("h", r, c))
                ax.plot(xs, ys, color="black" if board.h[r][c] == "A" else "#555", lw=5, zorder=3)
    for r in range(board.rows):
        for c in range(board.cols + 1):
            if board.v[r][c]:
                xs, ys = segment(("v", r, c))
                ax.plot(xs, ys, color="black" if board.v[r][c] == "A" else "#555", lw=5, zorder=3)

    # Undrawn lines, colored by minimax value, with the number printed on each.
    best = max(vals.values())
    for move, value in vals.items():
        xs, ys = segment(move)
        is_best = value == best
        ax.plot(xs, ys, color=cmap(norm(value)), lw=9, solid_capstyle="round", zorder=2)
        if is_best:   # outline every line tied for best
            ax.plot(xs, ys, color="black", lw=13, solid_capstyle="round", zorder=1.5)
            ax.plot(xs, ys, color=cmap(norm(value)), lw=9, solid_capstyle="round", zorder=2)
        mx, my = sum(xs) / 2, sum(ys) / 2
        ax.text(mx, my, f"{value:+.0f}", ha="center", va="center", fontsize=9,
                fontweight="bold", zorder=5,
                bbox=dict(boxstyle="round,pad=0.15", fc="white", ec="none", alpha=0.85))

    # Dots.
    for r in range(board.rows + 1):
        for c in range(board.cols + 1):
            ax.plot(c, -r, "o", color="black", ms=9, zorder=4)

    ax.set_xlim(-0.3, board.cols + 0.3)
    ax.set_ylim(-board.rows - 0.3, 0.3)
    ax.set_aspect("equal")
    ax.axis("off")
    ax.set_title(title, fontsize=13)

    cbar = fig.colorbar(ScalarMappable(norm=norm, cmap=cmap), ax=ax, shrink=0.7, pad=0.02)
    cbar.set_label(f"Minimax value (AI - opponent) at depth {depth}")

    note = ("Colored lines = still open. Black outline = best move(s) for the AI.\n"
            "Black lines = AI's, gray = opponent's. Faded numbers = box terrain value.")
    fig.text(0.5, 0.02, note, ha="center", fontsize=9, color="#444")
    fig.tight_layout(rect=(0, 0.05, 1, 1))
    if path:
        fig.savefig(path, dpi=160)
        print(f"Saved {os.path.abspath(path)}")
    return fig


def main():
    p = argparse.ArgumentParser()
    p.add_argument("map", nargs="?", default="valley", choices=list(TERRAIN_MAPS))
    p.add_argument("--depth", type=int, default=4)
    p.add_argument("--lines", type=int, default=12, help="lines already drawn in the position")
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--save", metavar="FILE", help="also save a PNG, e.g. --save heatmap.png")
    args = p.parse_args()

    board = make_position(TERRAIN_MAPS[args.map], args.lines, args.seed)
    vals = move_values(board, args.depth)
    best = max(vals, key=vals.get)
    print(f"Best move for AI: {best[0]} {best[1]} {best[2]}  (value {vals[best]:+})")
    title = (f"AI move values - {args.map} map, {args.lines} lines drawn\n"
             f"Score so far: AI {board.scores['A']}, Opponent {board.scores['P']}")
    draw(board, vals, args.depth, title, args.save)
    plt.show()   # opens a window; use its save icon to keep the image


if __name__ == "__main__":
    main()
