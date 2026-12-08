# CS471 Final Project: Terrain Dots and Boxes

Dots and Boxes on a 4x4 dot grid (3x3 boxes) where every box has a terrain value, and some values are negative. This is an analog for ground with different tactical value: grabbing every box is not always the right move. The AI uses **minimax with alpha-beta pruning** (CS471 adversarial search) and looks 4 moves ahead.

**Team:** Grace Kurian, Kate Unger, Heipoe Gillet

## Setup
- **Python 3.8 or newer.** The game, AI, tests and experiments use only the standard library.
- **matplotlib** is needed only for `heatmap.py`:
  ```
  pip install -r requirements.txt
  ```
- **Get the code:**
  ```
  git clone https://github.com/gracemkur/cs471-dots-and-boxes.git
  cd cs471-dots-and-boxes
  ```

## How to run
```
python play.py          # play against the AI in the terminal
python test_game.py     # 8 correctness tests (under 1 second)
python evaluate.py      # main experiment: 300 games -> results/games.csv (~15 seconds)
python analysis.py      # depth, pruning and loss replays -> results/*.csv (~2 minutes)
python heatmap.py       # picture of every open line's minimax value (needs matplotlib)
python heatmap.py ridge --lines 8 --save my_heatmap.png   # other positions
```
On some systems, use `python3` instead of `python`.

## Reproducing our results
Random seed **471** is set once at the start of `evaluate.py`, so every run plays exactly the same games and prints exactly the same numbers. `analysis.py` reuses the same random states, so its depth-4 rows match `evaluate.py`. The CSVs in `results/` are the ones behind our slides and report. Only the timing numbers (milliseconds per move) depend on the computer.

## How to play
Dots are numbered by row (down) and column (across), starting at 0.
- `h r c`: horizontal line from dot (r, c) to dot (r, c+1)
- `v r c`: vertical line from dot (r, c) to dot (r+1, c)

Finishing the 4th side of a box claims it, adds its terrain value (which can be negative) to your score, and gives you another turn. Your lines show as `-----` and `|`, and the AI's lines show as `=====` and `#`.

## Files
| File | What it does |
|---|---|
| `board.py` | Terrain maps, lines, boxes, scoring, extra-turn rule, ASCII display |
| `minimax.py` | Minimax + alpha-beta; evaluation = AI score - opponent score. Has a pruning on/off switch and a counter of boards searched for the experiments |
| `opponents.py` | Three baselines: random, greedy, cautious |
| `play.py` | Terminal game: human (P) vs AI (A) |
| `test_game.py` | 8 correctness tests |
| `evaluate.py` | Main experiment: AI vs each baseline, 100 games each |
| `analysis.py` | Pruning counts, depth comparison, replays of every loss at deeper depths |
| `heatmap.py` | Draws the board with each open line colored by its minimax value |
| `results/` | CSV output of the experiments, plus a saved heatmap |

## Baselines
| Baseline | Strategy |
|---|---|
| Random | Any legal line |
| Greedy | The move that scores the most points this turn; no look-ahead |
| Cautious | Most points this turn, minus the value of any good box it would leave with 3 sides for the opponent. A reasonable hand-written strategy, but only one move deep |

## Experiments and controls
Every opponent plays the **same 100 games**: 50 on each map, the AI moving first in 50 and second in 50, all from seed 471.

1. **AI vs baselines** (`evaluate.py`): 100 games each at depth 4. Metrics: wins, average score margin with a 95% confidence interval, splits by map and by who moves first, boxes owned, negative terrain held.
2. **Alpha-beta vs plain minimax** (`analysis.py` part 1): boards searched at depths 1-4 for the first move, and whether both choose the same move.
3. **Search depth** (`analysis.py` part 2): depths 1-5 against greedy and cautious, 100 games each, plus time per move for depths 1-6.
4. **Loss replays** (`analysis.py` part 3): every game the depth-4 AI lost, replayed with identical opponent choices at depths 5 and 6.

## Key results
| | Random | Greedy | Cautious |
|---|---|---|---|
| AI wins (of 100) | 100 | 99 | 89 |
| Average margin (95% CI) | +14.54 (±1.09) | +12.46 (±1.06) | +7.64 (±1.34) |

- Alpha-beta searches 99.4% fewer boards than plain minimax at depth 4 (267,745 vs 1,631) and picks the same move.
- Against greedy, depth 2 and higher all win 97-99 games. Against cautious, wins rise from 75 (depth 3) to 89 (depth 4) to 92 (depth 5). Depth 5 takes about 8x longer per move.
- The AI holds more negative terrain than greedy (-6.32 vs -2.68 per game) but still wins: in 120 of 151 turns where it took a negative box, it gained points overall that turn.
- 9 of the 11 depth-4 losses become wins at depth 6 (horizon effect).

## Correctness tests
`test_game.py` checks:
1. Completing a box adds its value and gives an extra turn.
2. The turn switches when no box is completed.
3. Capturing a negative box lowers the score.
4. The AI completes a high-value (8) box when one is available.
5. The AI avoids completing a negative (-2) box when it has other moves.
6. Minimax gives the same player another move after a capture (it finds both boxes in a 2-box run).
7. Alpha-beta returns the same value and move as plain minimax on 20 random boards.
8. The cautious baseline never draws the 3rd side of a valuable box.

## AI use
AI coding assistants (Claude) were used to help write this code, as permitted by the course. Every team member has reviewed it and can explain it.
