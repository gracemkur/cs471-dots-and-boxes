CS471 Final Project: Terrain Dots and Boxes

Dots and Boxes on a 4x4 dot grid (3x3 boxes). Each box has a terrain value, and some values are negative, so capturing every box you can is not always the best strategy. The AI uses minimax with alpha-beta pruning (CS471 adversarial search).

Team: Grace Kurian, Kate Unger, Heipoe Gillet

Setup Dependencies: Python 3.8 or newer. No other packages are needed (standard library only). Get the code: git clone 
github.com
 cd cs471-dots-and-boxes How to run python play.py # play against the AI in the terminal python test_game.py # correctness tests (7 checks) python evaluate.py # AI vs random and greedy, 100 games each, writes results.csv (~1 min) python analysis.py # depth 1-5 tradeoff + alpha-beta node counts, writes depth_results.csv and pruning_results.csv (~2 min)

On some systems, use python3 instead of python.

How to play

Dots are numbered by row (down) and column (across), starting at 0.

h r c: horizontal line from dot (r, c) to dot (r, c+1) v r c: vertical line from dot (r, c) to dot (r+1, c)

Finishing the 4th side of a box claims it, adds its terrain value (which can be negative) to your score, and gives you another turn. Your lines show as ----- and |, and the AI's lines show as ===== and #.

Files File What it does board.py Terrain maps, lines, boxes, scoring, extra-turn rule, ASCII display minimax.py Minimax + alpha-beta; evaluation = AI score - opponent score opponents.py Random and greedy baseline opponents play.py Terminal game: human (P) vs AI (A) test_game.py Correctness tests for game rules and AI decisions evaluate.py Win rate and average score difference over 200 games; logs every game to results.csv analysis.py Search-depth tradeoff and alpha-beta pruning measurements PROGRESS.md Checkpoint progress summary Correctness tests

test_game.py checks:

Completing a box adds its value and gives an extra turn. The turn switches when no box is completed. Capturing a negative box lowers the score. The AI completes a high-value (8) box when one is available. The AI avoids completing a negative (-2) box when it has other moves. The AI keeps its turn by capturing when that is worth more (extra-turn rule). Alpha-beta pruning returns the same value as plain minimax (pruning never changes the answer).

Reproducibility

evaluate.py and analysis.py use a fixed random seed (471), so every run produces the same numbers.

Results (seed 471)

AI vs random: 100/100 wins, average score difference +14.54 (95% CI +/-1.09) AI vs greedy: 99/100 wins, average score difference +12.46 (95% CI +/-1.06) Alpha-beta at depth 4 searches 1,631 positions instead of 267,745 (99.4% fewer) with the same result. AI use

AI coding assistants (Claude) were used to help write this code, as permitted by the course. Every team member has reviewed it and can explain it.
