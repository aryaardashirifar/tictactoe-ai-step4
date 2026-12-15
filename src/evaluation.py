"""
ابزارهای ارزیابی (نقش: داده و ارزیابی) — گام‌های ۴ و ۵

  CachedMinimaxAgent    همان MinimaxAgent پروژه با حافظه (سریع‌تر، خروجی یکسان)
  evaluate_matchup      بازی‌های رفت‌وبرگشتی + Score + بازه اطمینان ۹۵٪
  optimal_move_rate     نرخ حرکت بهینه روی وضعیت‌های مجموعه آزمون
  run_experiment        اجرای کامل جدول مقایسه گام ۴
"""

import math
import random

import numpy as np
import pandas as pd

from tictactoe import Board, MinimaxAgent, RandomAgent, X, O
from win_block_agent import WinBlockAgent, WinBlockPositionalAgent

SEED = 42


class CachedMinimaxAgent(MinimaxAgent):
    """MinimaxAgent با حافظه؛ برای هر (صفحه، نوبت) فقط یک‌بار جست‌وجو می‌کند."""

    def __init__(self):
        self._cache = {}

    def choose(self, board):
        key = (tuple(board.cells), board.turn)
        if key not in self._cache:
            self._cache[key] = super().choose(board)
        return self._cache[key]


# نام عامل ← تابع ساخت عامل با seed
AGENTS = {
    "Random (baseline)": lambda s: RandomAgent(random.Random(s)),
    "WinBlock": lambda s: WinBlockAgent(random.Random(s)),
    "WinBlock+Positional": lambda s: WinBlockPositionalAgent(random.Random(s)),
    "Minimax (upper bound)": lambda s: CachedMinimaxAgent(),
}
OPPONENTS = {
    "Random": lambda s: RandomAgent(random.Random(s)),
    "Minimax": lambda s: CachedMinimaxAgent(),
}


def play(agent_x, agent_o):
    board = Board()
    agents = {X: agent_x, O: agent_o}
    while not board.is_over():
        board.play(agents[board.turn].choose(board))
    return board.winner()


def evaluate_matchup(agent, opponent, n_games=2000):
    """نیمی از بازی‌ها را عامل شروع می‌کند. امتیاز هر بازی: برد ۱، مساوی ۰٫۵، باخت ۰."""
    res = {"win": 0, "draw": 0, "loss": 0}
    scores = []
    for i in range(n_games):
        if i % 2 == 0:
            w, mine = play(agent, opponent), X
        else:
            w, mine = play(opponent, agent), O
        if w is None:
            res["draw"] += 1; scores.append(0.5)
        elif w == mine:
            res["win"] += 1; scores.append(1.0)
        else:
            res["loss"] += 1; scores.append(0.0)
    scores = np.array(scores)
    se = scores.std(ddof=1) / math.sqrt(n_games) if n_games > 1 else 0.0
    res.update({"n": n_games, "score": scores.mean(), "se": se, "ci95": 1.96 * se})
    return res


def run_experiment(n_games=2000, seed=SEED):
    rows = []
    for a_name, a_make in AGENTS.items():
        for o_name, o_make in OPPONENTS.items():
            r = evaluate_matchup(a_make(seed), o_make(seed + 1), n_games)
            r.update({"agent": a_name, "opponent": o_name})
            rows.append(r)
    df = pd.DataFrame(rows)
    for k in ("win", "draw", "loss"):
        df[f"{k}_pct"] = df[k] / df.n * 100
    return df[["agent", "opponent", "n", "win", "draw", "loss",
               "win_pct", "draw_pct", "loss_pct", "score", "ci95"]]


# ---------------------------- حرکت بهینه روی مجموعه آزمون ----------------------------

def row_to_board(row):
    b = Board()
    b.cells = [int(row[f"c{i}"]) for i in range(9)]
    b.turn = int(row["turn"])
    return b


def optimal_move_rate(agent, states, samples=20):
    """میانگین احتمال انتخاب یکی از best_moves روی وضعیت‌های غیرپایانی (نمونه‌گیری مونت‌کارلو)."""
    hits = total = 0
    for _, row in states[~states.is_terminal].iterrows():
        board = row_to_board(row)
        best = {int(m) for m in str(row.best_moves).split()}
        for _ in range(samples):
            hits += agent.choose(board) in best
            total += 1
    return hits / total


def random_optimal_rate_exact(states):
    """مقدار دقیق نظری برای عامل تصادفی: میانگین |best| / |legal|."""
    s = states[~states.is_terminal]
    legal = 9 - s.depth
    return float((s.n_best / legal).mean())
