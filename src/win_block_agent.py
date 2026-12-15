"""
عامل‌های قاعده‌محور برای گام ۴ (ویژگی جدید)

توجه: این فایل را نقش «کدنویسی» می‌تواند با ویژگی جدید نهایی گروه جایگزین یا ادغام کند.
برای انجام ارزیابی گام ۴ دو نسخه ساده قاعده‌محور در اینجا آماده شده است:

  WinBlockAgent            برنده شو، وگرنه بلاک کن، وگرنه تصادفی
  WinBlockPositionalAgent  برنده شو، وگرنه بلاک کن، وگرنه وسط > گوشه > لبه
                           (الهام‌گرفته از EDA: خانه وسط مهم‌ترین خانه است)
"""

import random

from tictactoe import WIN_LINES, EMPTY, X, O

CENTER = [4]
CORNERS = [0, 2, 6, 8]
EDGES = [1, 3, 5, 7]


def completing_moves(board, player):
    """خانه‌های خالی که با گذاشتن مهره بازیکن، یک خط سه‌تایی را کامل می‌کنند."""
    out = []
    for a, b, c in WIN_LINES:
        line = [board.cells[a], board.cells[b], board.cells[c]]
        if line.count(player) == 2 and line.count(EMPTY) == 1:
            out.append((a, b, c)[line.index(EMPTY)])
    return out


class WinBlockAgent:
    """برنده شو → بلاک کن → حرکت تصادفی."""

    def __init__(self, rng=None):
        self.rng = rng or random.Random()

    def choose(self, board):
        me = board.turn
        opp = O if me == X else X
        wins = completing_moves(board, me)
        if wins:
            return wins[0]
        blocks = completing_moves(board, opp)
        if blocks:
            return blocks[0]
        return self.rng.choice(board.legal_moves())


class WinBlockPositionalAgent(WinBlockAgent):
    """برنده شو → بلاک کن → وسط → گوشه (تصادفی) → لبه (تصادفی)."""

    def choose(self, board):
        me = board.turn
        opp = O if me == X else X
        wins = completing_moves(board, me)
        if wins:
            return wins[0]
        blocks = completing_moves(board, opp)
        if blocks:
            return blocks[0]
        legal = set(board.legal_moves())
        for tier in (CENTER, CORNERS, EDGES):
            options = [m for m in tier if m in legal]
            if options:
                return self.rng.choice(options)
        return self.rng.choice(sorted(legal))
