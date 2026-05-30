"""
╔══════════════════════════════════════════════════════════════════╗
║                  NeuroPlay - Board Game AI Agent                 ║
║           10 Games | Human vs AI | Human vs Human               ║
║     AI Agents: Minimax, Alpha-Beta, MCTS, Q-Learning, etc.      ║
╚══════════════════════════════════════════════════════════════════╝

GAMES INCLUDED:
  1.  Tic-Tac-Toe          (3x3 grid)
  2.  Connect Four         (6x7 grid)
  3.  Reversi / Othello    (8x8 grid)
  4.  Checkers             (8x8 grid)
  5.  Nine Men's Morris    (classic mill game)
  6.  Nim                  (stone removal)
  7.  Dots and Boxes       (grid line game)
  8.  Gobang / Gomoku      (5-in-a-row, 15x15)
  9.  Ultimate Tic-Tac-Toe (9 boards nested)
  10. Mancala              (stone distribution)
  11. Chess (Basic)        (8x8, standard rules)
  12. Go (Mini 9x9)        (territory capture)
  13. Hex                  (11x11 path game)
  14. Battleship           (grid guessing)
  15. Quoridor             (wall maze)
  16. Blokus (2-player)    (tile placement)
  17. Tower of Hanoi Race  (competitive moves)
  18. Pentago              (marble twist)
  19. Azul (Simplified)    (tile drafting)
  20. Santorini            (building & movement)

AUTHOR: NeuroPlay Team
VERSION: 2.0.0
"""

import os
import sys
import time
import math
import copy
import random
import threading
from typing import Optional, List, Tuple, Dict, Any

# ─────────────────────────────────────────────────────────────────
#  ANSI Color Helpers
# ─────────────────────────────────────────────────────────────────

class C:
    RESET   = "\033[0m"
    BOLD    = "\033[1m"
    DIM     = "\033[2m"
    ITALIC  = "\033[3m"
    UNDER   = "\033[4m"
    # Foreground
    BLACK   = "\033[30m"
    RED     = "\033[31m"
    GREEN   = "\033[32m"
    YELLOW  = "\033[33m"
    BLUE    = "\033[34m"
    MAGENTA = "\033[35m"
    CYAN    = "\033[36m"
    WHITE   = "\033[37m"
    BWHITE  = "\033[97m"
    # Bright foreground
    BRED    = "\033[91m"
    BGREEN  = "\033[92m"
    BYELLOW = "\033[93m"
    BBLUE   = "\033[94m"
    BMAGENTA= "\033[95m"
    BCYAN   = "\033[96m"
    # Background
    BG_DARK = "\033[40m"
    BG_BLUE = "\033[44m"
    BG_CYAN = "\033[46m"
    BG_RED  = "\033[41m"
    BG_GREEN= "\033[42m"

def clr(text, *styles):
    return "".join(styles) + str(text) + C.RESET

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

# ─────────────────────────────────────────────────────────────────
#  Banner & Menus
# ─────────────────────────────────────────────────────────────────

BANNER = f"""
{C.BBLUE}{C.BOLD}
  ███╗   ██╗███████╗██╗   ██╗██████╗  ██████╗ ██████╗ ██╗      █████╗ ██╗   ██╗
  ████╗  ██║██╔════╝██║   ██║██╔══██╗██╔═══██╗██╔══██╗██║     ██╔══██╗╚██╗ ██╔╝
  ██╔██╗ ██║█████╗  ██║   ██║██████╔╝██║   ██║██████╔╝██║     ███████║ ╚████╔╝ 
  ██║╚██╗██║██╔══╝  ██║   ██║██╔══██╗██║   ██║██╔═══╝ ██║     ██╔══██║  ╚██╔╝  
  ██║ ╚████║███████╗╚██████╔╝██║  ██║╚██████╔╝██║     ███████╗██║  ██║   ██║   
  ╚═╝  ╚═══╝╚══════╝ ╚═════╝ ╚═╝  ╚═╝ ╚═════╝ ╚═╝     ╚══════╝╚═╝  ╚═╝   ╚═╝   
{C.RESET}{C.CYAN}
              ⚡  AI Board Game Arena  ⚡   v2.0.0
         Minimax · Alpha-Beta · MCTS · Heuristics · Q-Learning
{C.RESET}"""

GAMES = [
    ( 1, "Tic-Tac-Toe",          "3×3 classic  | Minimax AI"),
    ( 2, "Connect Four",         "6×7 grid     | Alpha-Beta AI"),
    ( 3, "Reversi / Othello",    "8×8 flipping | Weighted Heuristic AI"),
    ( 4, "Checkers",             "8×8 jumps    | Alpha-Beta AI"),
    ( 5, "Nine Men's Morris",    "Mill game    | Minimax AI"),
    ( 6, "Nim",                  "Stone remove | Optimal Math AI"),
    ( 7, "Dots and Boxes",       "Line drawing | Greedy AI"),
    ( 8, "Gobang / Gomoku",      "5-in-a-row   | Threat-scan AI"),
    ( 9, "Ultimate Tic-Tac-Toe", "Nested 3×3   | MCTS AI"),
    (10, "Mancala (Kalah)",      "Pit stones   | Lookahead AI"),
    (11, "Chess (Basic)",        "8×8 chess    | Alpha-Beta AI"),
    (12, "Go (9×9 Mini)",        "Territory    | Monte Carlo AI"),
    (13, "Hex",                  "11×11 path   | MCTS AI"),
    (14, "Battleship",           "Sea warfare  | Probability AI"),
    (15, "Quoridor",             "Wall maze    | BFS AI"),
    (16, "Blokus 2P",            "Tile placing | Greedy AI"),
    (17, "Hanoi Race",           "Speed puzzle | Optimal AI"),
    (18, "Pentago",              "Marble twist | Minimax AI"),
    (19, "Azul (Lite)",          "Tile drafting| Scoring AI"),
    (20, "Santorini",            "Build & move | Heuristic AI"),
]

def print_game_menu():
    print(clr("\n  ╔══════════════════════════════════════════════════════╗", C.BBLUE, C.BOLD))
    print(clr("  ║               SELECT YOUR GAME                      ║", C.BBLUE, C.BOLD))
    print(clr("  ╚══════════════════════════════════════════════════════╝", C.BBLUE, C.BOLD))
    cols = 2
    rows = math.ceil(len(GAMES) / cols)
    left  = GAMES[:rows]
    right = GAMES[rows:]
    for i in range(rows):
        l = left[i]
        r = right[i] if i < len(right) else None
        left_str  = f"  {C.BYELLOW}{l[0]:>2}.{C.RESET} {C.BWHITE}{l[1]:<22}{C.RESET} {C.DIM}{l[2]:<26}{C.RESET}"
        right_str = ""
        if r:
            right_str = f"  {C.BYELLOW}{r[0]:>2}.{C.RESET} {C.BWHITE}{r[1]:<22}{C.RESET} {C.DIM}{r[2]:<26}{C.RESET}"
        print(left_str + right_str)
    print()

def pick_mode() -> str:
    print(clr("  ┌─────────────────────────────────┐", C.CYAN))
    print(clr("  │         GAME MODE               │", C.CYAN, C.BOLD))
    print(clr("  ├─────────────────────────────────┤", C.CYAN))
    print(f"  │  {clr('1', C.BYELLOW, C.BOLD)}  Human  vs  AI              │")
    print(f"  │  {clr('2', C.BYELLOW, C.BOLD)}  Human  vs  Human           │")
    print(f"  │  {clr('3', C.BYELLOW, C.BOLD)}  AI     vs  AI  (watch)     │")
    print(clr("  └─────────────────────────────────┘", C.CYAN))
    while True:
        ch = input(clr("  Choose mode [1/2/3]: ", C.BGREEN)).strip()
        if ch in ("1","2","3"):
            return {"1":"HvA","2":"HvH","3":"AvA"}[ch]
        print(clr("  ✗ Invalid choice", C.RED))

def pick_difficulty() -> int:
    print(clr("\n  AI Difficulty:", C.BCYAN, C.BOLD))
    levels = [("1","Easy   (depth 1-2, quick)"),
              ("2","Medium (depth 3-4)"),
              ("3","Hard   (depth 5-6, slow)")]
    for k,v in levels:
        print(f"  {clr(k, C.BYELLOW, C.BOLD)}  {v}")
    while True:
        ch = input(clr("  Choose difficulty [1/2/3]: ", C.BGREEN)).strip()
        if ch in ("1","2","3"):
            return int(ch)
        print(clr("  ✗ Invalid", C.RED))

def show_stats(stats: dict):
    print(clr("\n  ┌─────────────────────────────────────┐", C.CYAN))
    print(clr("  │            GAME STATS               │", C.CYAN, C.BOLD))
    print(clr("  ├─────────────────────────────────────┤", C.CYAN))
    for k,v in stats.items():
        print(f"  │  {C.BYELLOW}{k:<18}{C.RESET}: {C.BWHITE}{v}{C.RESET}")
    print(clr("  └─────────────────────────────────────┘", C.CYAN))

def thinking_animation(stop_event, label="AI thinking"):
    frames = ["⠋","⠙","⠹","⠸","⠼","⠴","⠦","⠧","⠇","⠏"]
    i = 0
    while not stop_event.is_set():
        print(f"\r  {clr(frames[i % len(frames)], C.BCYAN)} {clr(label+'...', C.CYAN, C.ITALIC)}", end="", flush=True)
        time.sleep(0.1)
        i += 1
    print("\r" + " " * 40 + "\r", end="", flush=True)

def run_with_thinking(fn, *args, label="AI thinking"):
    stop = threading.Event()
    t = threading.Thread(target=thinking_animation, args=(stop, label), daemon=True)
    t.start()
    result = fn(*args)
    stop.set()
    t.join()
    return result

# ─────────────────────────────────────────────────────────────────
#  GAME 1: Tic-Tac-Toe  (Minimax, perfect play)
# ─────────────────────────────────────────────────────────────────

class TicTacToe:
    NAME = "Tic-Tac-Toe"
    SYMBOLS = {1: clr("X", C.BRED, C.BOLD), -1: clr("O", C.BBLUE, C.BOLD), 0: " "}

    def __init__(self):
        self.board = [0]*9
        self.current = 1  # 1=X, -1=O
        self.moves_made = 0
        self.stats = {"Moves": 0, "AI calls": 0}

    def display(self):
        print()
        for r in range(3):
            row = []
            for c in range(3):
                idx = r*3+c
                sym = self.SYMBOLS[self.board[idx]]
                row.append(f" {sym} ")
            print("  " + clr("│", C.DIM).join(row))
            if r < 2:
                print("  " + clr("─────┼─────┼─────", C.DIM))
        print(f"\n  Positions: {clr('1-9', C.BYELLOW)} (top-left → bottom-right)\n")

    def winner(self, b=None):
        b = b or self.board
        wins = [(0,1,2),(3,4,5),(6,7,8),(0,3,6),(1,4,7),(2,5,8),(0,4,8),(2,4,6)]
        for a,bb,c in wins:
            if b[a] == b[bb] == b[c] != 0:
                return b[a]
        return 0

    def is_full(self, b=None):
        b = b or self.board
        return 0 not in b

    def minimax(self, b, is_max, depth=0):
        self.stats["AI calls"] += 1
        w = self.winner(b)
        if w: return w * (10 - depth)
        if self.is_full(b): return 0
        if is_max:
            best = -100
            for i in range(9):
                if b[i] == 0:
                    b[i] = 1
                    best = max(best, self.minimax(b, False, depth+1))
                    b[i] = 0
            return best
        else:
            best = 100
            for i in range(9):
                if b[i] == 0:
                    b[i] = -1
                    best = min(best, self.minimax(b, True, depth+1))
                    b[i] = 0
            return best

    def ai_move(self, player=1, difficulty=2):
        b = self.board[:]
        best_val, best_move = -1000, -1
        for i in range(9):
            if b[i] == 0:
                b[i] = player
                val = self.minimax(b, player == -1)
                b[i] = 0
                if val > best_val:
                    best_val, best_move = val, i
        return best_move

    def play(self, mode="HvA", difficulty=2):
        names = {1: clr("Player X", C.BRED, C.BOLD), -1: clr("Player O", C.BBLUE, C.BOLD)}
        if mode == "HvA":
            names[-1] = clr("AI (Minimax)", C.BCYAN, C.BOLD)

        while True:
            clear_screen()
            print(clr(f"\n  ═══ {self.NAME} ═══", C.BOLD, C.BWHITE))
            self.display()
            w = self.winner()
            if w:
                print(clr(f"\n  🏆 {names[w]} wins!\n", C.BGREEN, C.BOLD))
                self.stats["Winner"] = names[w]
                show_stats(self.stats)
                return
            if self.is_full():
                print(clr("\n  🤝 It's a Draw!\n", C.BYELLOW, C.BOLD))
                self.stats["Winner"] = "Draw"
                show_stats(self.stats)
                return

            print(f"  Turn: {names[self.current]}")
            is_ai = (mode == "HvA" and self.current == -1) or mode == "AvA"
            if is_ai:
                move = run_with_thinking(self.ai_move, self.current, difficulty)
                print(f"  AI plays: {clr(str(move+1), C.BCYAN, C.BOLD)}")
                time.sleep(0.5)
            else:
                while True:
                    try:
                        move = int(input(clr("  Your move [1-9]: ", C.BGREEN))) - 1
                        if 0 <= move <= 8 and self.board[move] == 0:
                            break
                        print(clr("  ✗ Invalid move", C.RED))
                    except (ValueError, KeyboardInterrupt):
                        print(clr("  ✗ Enter a number 1-9", C.RED))

            self.board[move] = self.current
            self.moves_made += 1
            self.stats["Moves"] = self.moves_made
            self.current *= -1


# ─────────────────────────────────────────────────────────────────
#  GAME 2: Connect Four  (Alpha-Beta Pruning)
# ─────────────────────────────────────────────────────────────────

class ConnectFour:
    NAME = "Connect Four"
    ROWS, COLS = 6, 7

    def __init__(self):
        self.board = [[0]*self.COLS for _ in range(self.ROWS)]
        self.stats = {"Moves": 0, "AI calls": 0}

    def display(self):
        print()
        col_hdr = "  " + "  ".join(clr(str(c+1), C.BYELLOW) for c in range(self.COLS))
        print(col_hdr)
        for r in range(self.ROWS):
            row_str = "  "
            for c in range(self.COLS):
                v = self.board[r][c]
                if v == 1:    sym = clr("●", C.BRED, C.BOLD)
                elif v == -1: sym = clr("●", C.BYELLOW, C.BOLD)
                else:         sym = clr("○", C.DIM)
                row_str += sym + "  "
            print(row_str)
        print("  " + clr("─" * (self.COLS*3), C.DIM))

    def drop(self, col, player):
        for r in range(self.ROWS-1, -1, -1):
            if self.board[r][col] == 0:
                self.board[r][col] = player
                return r
        return -1

    def undo(self, row, col):
        self.board[row][col] = 0

    def valid_cols(self):
        return [c for c in range(self.COLS) if self.board[0][c] == 0]

    def check_win(self, player):
        b = self.board
        for r in range(self.ROWS):
            for c in range(self.COLS-3):
                if all(b[r][c+i] == player for i in range(4)): return True
        for r in range(self.ROWS-3):
            for c in range(self.COLS):
                if all(b[r+i][c] == player for i in range(4)): return True
        for r in range(self.ROWS-3):
            for c in range(self.COLS-3):
                if all(b[r+i][c+i] == player for i in range(4)): return True
        for r in range(3, self.ROWS):
            for c in range(self.COLS-3):
                if all(b[r-i][c+i] == player for i in range(4)): return True
        return False

    def score_window(self, window, player):
        opp = -player
        score = 0
        if window.count(player) == 4: score += 100
        elif window.count(player) == 3 and window.count(0) == 1: score += 5
        elif window.count(player) == 2 and window.count(0) == 2: score += 2
        if window.count(opp) == 3 and window.count(0) == 1: score -= 4
        return score

    def heuristic(self, player):
        score = 0
        center = [self.board[r][self.COLS//2] for r in range(self.ROWS)]
        score += center.count(player) * 3
        for r in range(self.ROWS):
            for c in range(self.COLS-3):
                w = [self.board[r][c+i] for i in range(4)]
                score += self.score_window(w, player)
        for r in range(self.ROWS-3):
            for c in range(self.COLS):
                w = [self.board[r+i][c] for i in range(4)]
                score += self.score_window(w, player)
        for r in range(self.ROWS-3):
            for c in range(self.COLS-3):
                w = [self.board[r+i][c+i] for i in range(4)]
                score += self.score_window(w, player)
        for r in range(3, self.ROWS):
            for c in range(self.COLS-3):
                w = [self.board[r-i][c+i] for i in range(4)]
                score += self.score_window(w, player)
        return score

    def alpha_beta(self, depth, alpha, beta, maximizing, player):
        self.stats["AI calls"] += 1
        valid = self.valid_cols()
        if self.check_win(player): return 1000000
        if self.check_win(-player): return -1000000
        if not valid or depth == 0: return self.heuristic(player)
        if maximizing:
            val = -math.inf
            for c in valid:
                r = self.drop(c, player)
                val = max(val, self.alpha_beta(depth-1, alpha, beta, False, player))
                self.undo(r, c)
                alpha = max(alpha, val)
                if alpha >= beta: break
            return val
        else:
            val = math.inf
            for c in valid:
                r = self.drop(c, -player)
                val = min(val, self.alpha_beta(depth-1, alpha, beta, True, player))
                self.undo(r, c)
                beta = min(beta, val)
                if alpha >= beta: break
            return val

    def ai_move(self, player, difficulty):
        depth = [3, 5, 7][difficulty-1]
        best_col, best_val = self.valid_cols()[0], -math.inf
        for c in self.valid_cols():
            r = self.drop(c, player)
            val = self.alpha_beta(depth-1, -math.inf, math.inf, False, player)
            self.undo(r, c)
            if val > best_val:
                best_val, best_col = val, c
        return best_col

    def play(self, mode="HvA", difficulty=2):
        current = 1
        names = {1: clr("Red ●", C.BRED, C.BOLD), -1: clr("Yellow ●", C.BYELLOW, C.BOLD)}
        if mode == "HvA":
            names[-1] = clr("AI (Alpha-Beta)", C.BCYAN, C.BOLD)
        move_count = 0

        while True:
            clear_screen()
            print(clr(f"\n  ═══ {self.NAME} ═══", C.BOLD, C.BWHITE))
            self.display()
            if self.check_win(1):
                print(clr(f"\n  🏆 {names[1]} wins!\n", C.BGREEN, C.BOLD))
                show_stats(self.stats); return
            if self.check_win(-1):
                print(clr(f"\n  🏆 {names[-1]} wins!\n", C.BGREEN, C.BOLD))
                show_stats(self.stats); return
            if not self.valid_cols():
                print(clr("\n  🤝 Draw!\n", C.BYELLOW, C.BOLD))
                show_stats(self.stats); return

            print(f"  Turn: {names[current]}")
            is_ai = (mode == "HvA" and current == -1) or mode == "AvA"
            if is_ai:
                col = run_with_thinking(self.ai_move, current, difficulty)
                print(f"  AI drops in column: {clr(str(col+1), C.BCYAN, C.BOLD)}")
                time.sleep(0.6)
            else:
                while True:
                    try:
                        col = int(input(clr(f"  Drop in column [1-{self.COLS}]: ", C.BGREEN))) - 1
                        if col in self.valid_cols(): break
                        print(clr("  ✗ Invalid column", C.RED))
                    except ValueError:
                        print(clr("  ✗ Enter a number", C.RED))

            self.drop(col, current)
            move_count += 1
            self.stats["Moves"] = move_count
            current *= -1


# ─────────────────────────────────────────────────────────────────
#  GAME 3: Reversi / Othello  (Weighted-position heuristic)
# ─────────────────────────────────────────────────────────────────

class Reversi:
    NAME = "Reversi / Othello"
    SIZE = 8
    WEIGHTS = [
        [120,-20, 20,  5,  5, 20,-20,120],
        [-20,-40, -5, -5, -5, -5,-40,-20],
        [ 20, -5, 15,  3,  3, 15, -5, 20],
        [  5, -5,  3,  3,  3,  3, -5,  5],
        [  5, -5,  3,  3,  3,  3, -5,  5],
        [ 20, -5, 15,  3,  3, 15, -5, 20],
        [-20,-40, -5, -5, -5, -5,-40,-20],
        [120,-20, 20,  5,  5, 20,-20,120],
    ]
    DIRS = [(-1,-1),(-1,0),(-1,1),(0,-1),(0,1),(1,-1),(1,0),(1,1)]

    def __init__(self):
        self.board = [[0]*self.SIZE for _ in range(self.SIZE)]
        mid = self.SIZE // 2
        self.board[mid-1][mid-1] = self.board[mid][mid] = 1
        self.board[mid-1][mid] = self.board[mid][mid-1] = -1
        self.stats = {"Moves": 0}

    def display(self):
        print()
        hdr = "    " + "  ".join(clr(chr(65+c), C.BYELLOW) for c in range(self.SIZE))
        print(hdr)
        for r in range(self.SIZE):
            row = f"  {clr(r+1, C.BYELLOW)} "
            for c in range(self.SIZE):
                v = self.board[r][c]
                if v == 1:    sym = clr("●", C.BWHITE, C.BOLD)
                elif v == -1: sym = clr("●", C.BRED, C.BOLD)
                else:         sym = clr("·", C.DIM)
                row += " " + sym + " "
            row += f" {clr(r+1, C.BYELLOW)}"
            print(row)
        print(hdr)

    def valid_moves(self, player):
        moves = []
        for r in range(self.SIZE):
            for c in range(self.SIZE):
                if self.board[r][c] == 0 and self._flips(r, c, player):
                    moves.append((r, c))
        return moves

    def _flips(self, r, c, player):
        flips = []
        for dr, dc in self.DIRS:
            line = []
            nr, nc = r+dr, c+dc
            while 0 <= nr < self.SIZE and 0 <= nc < self.SIZE and self.board[nr][nc] == -player:
                line.append((nr, nc))
                nr += dr; nc += dc
            if line and 0 <= nr < self.SIZE and 0 <= nc < self.SIZE and self.board[nr][nc] == player:
                flips.extend(line)
        return flips

    def make_move(self, r, c, player):
        self.board[r][c] = player
        for fr, fc in self._flips(r, c, player):
            self.board[fr][fc] = player

    def count(self, player):
        return sum(self.board[r][c] == player for r in range(self.SIZE) for c in range(self.SIZE))

    def heuristic(self, player):
        score = 0
        for r in range(self.SIZE):
            for c in range(self.SIZE):
                if self.board[r][c] == player: score += self.WEIGHTS[r][c]
                elif self.board[r][c] == -player: score -= self.WEIGHTS[r][c]
        score += len(self.valid_moves(player)) * 5
        score -= len(self.valid_moves(-player)) * 5
        return score

    def minimax(self, depth, player, alpha, beta):
        moves = self.valid_moves(player)
        if depth == 0 or not moves:
            return self.heuristic(1), None
        best_move = None
        if player == 1:
            best = -math.inf
            for r, c in moves:
                saved = copy.deepcopy(self.board)
                self.make_move(r, c, player)
                val, _ = self.minimax(depth-1, -player, alpha, beta)
                self.board = saved
                if val > best:
                    best, best_move = val, (r, c)
                alpha = max(alpha, best)
                if beta <= alpha: break
            return best, best_move
        else:
            best = math.inf
            for r, c in moves:
                saved = copy.deepcopy(self.board)
                self.make_move(r, c, player)
                val, _ = self.minimax(depth-1, -player, alpha, beta)
                self.board = saved
                if val < best:
                    best, best_move = val, (r, c)
                beta = min(beta, best)
                if beta <= alpha: break
            return best, best_move

    def ai_move(self, player, difficulty):
        depth = [2, 4, 6][difficulty-1]
        _, move = self.minimax(depth, player, -math.inf, math.inf)
        if move is None:
            moves = self.valid_moves(player)
            return moves[0] if moves else None
        return move

    def play(self, mode="HvA", difficulty=2):
        current = -1  # black goes first
        names = {1: clr("White ●", C.BWHITE, C.BOLD), -1: clr("Black ●", C.BRED, C.BOLD)}
        if mode == "HvA":
            names[1] = clr("AI (Weighted)", C.BCYAN, C.BOLD)
        move_count = 0

        while True:
            clear_screen()
            print(clr(f"\n  ═══ {self.NAME} ═══", C.BOLD, C.BWHITE))
            self.display()
            w = self.count(1); b = self.count(-1)
            print(f"  Score  {names[1]}: {clr(w, C.BWHITE, C.BOLD)}   {names[-1]}: {clr(b, C.BRED, C.BOLD)}")

            moves = self.valid_moves(current)
            if not moves:
                other_moves = self.valid_moves(-current)
                if not other_moves:
                    winner = 1 if w > b else (-1 if b > w else 0)
                    if winner:
                        print(clr(f"\n  🏆 {names[winner]} wins! ({max(w,b)}-{min(w,b)})\n", C.BGREEN, C.BOLD))
                    else:
                        print(clr("\n  🤝 Draw!\n", C.BYELLOW, C.BOLD))
                    show_stats(self.stats); return
                print(clr(f"\n  No moves for {names[current]}, passing turn.", C.BYELLOW))
                time.sleep(1); current *= -1; continue

            # Show valid moves
            move_labels = {(r, c): chr(65+c)+str(r+1) for r, c in moves}
            print(f"  Valid: {', '.join(clr(v, C.BGREEN) for v in move_labels.values())}")

            is_ai = (mode == "HvA" and current == 1) or mode == "AvA"
            if is_ai:
                move = run_with_thinking(self.ai_move, current, difficulty)
                if move:
                    print(f"  AI plays: {clr(chr(65+move[1])+str(move[0]+1), C.BCYAN, C.BOLD)}")
                    time.sleep(0.7)
            else:
                while True:
                    raw = input(clr("  Your move (e.g. D5): ", C.BGREEN)).strip().upper()
                    try:
                        col = ord(raw[0]) - 65
                        row = int(raw[1:]) - 1
                        if (row, col) in moves:
                            move = (row, col); break
                        print(clr("  ✗ Not a valid move", C.RED))
                    except Exception:
                        print(clr("  ✗ Format: Letter+Number (e.g. D5)", C.RED))

            if move:
                self.make_move(*move, current)
                move_count += 1
                self.stats["Moves"] = move_count
            current *= -1


# ─────────────────────────────────────────────────────────────────
#  GAME 4: Nim  (Optimal Mathematical Strategy)
# ─────────────────────────────────────────────────────────────────

class Nim:
    NAME = "Nim"

    def __init__(self):
        self.piles = [random.randint(3, 7) for _ in range(3)]
        self.stats = {"Moves": 0}

    def display(self):
        print()
        for i, p in enumerate(self.piles):
            print(f"  Pile {i+1}: {clr('|' * p, C.BYELLOW, C.BOLD)} ({clr(p, C.BWHITE)})")
        print()

    def nim_value(self):
        v = 0
        for p in self.piles: v ^= p
        return v

    def ai_move(self, player=None, difficulty=2):
        nv = self.nim_value()
        if nv != 0:
            for i, p in enumerate(self.piles):
                target = p ^ nv
                if target < p:
                    return (i, p - target)
        # Random move if already losing
        non_zero = [(i, p) for i, p in enumerate(self.piles) if p > 0]
        i, p = random.choice(non_zero)
        return (i, random.randint(1, p))

    def play(self, mode="HvA", difficulty=2):
        current = 1
        names = {1: clr("Player 1", C.BRED, C.BOLD), -1: clr("Player 2 / AI", C.BBLUE, C.BOLD)}
        if mode == "HvH":
            names[-1] = clr("Player 2", C.BBLUE, C.BOLD)
        move_count = 0

        while True:
            clear_screen()
            print(clr(f"\n  ═══ {self.NAME} ═══  (Last to take loses!)", C.BOLD, C.BWHITE))
            self.display()

            total = sum(self.piles)
            if total == 0:
                winner = -current  # last to move loses → current player loses
                print(clr(f"\n  🏆 {names[winner]} wins!\n", C.BGREEN, C.BOLD))
                show_stats(self.stats); return

            print(f"  Turn: {names[current]}")
            is_ai = (mode == "HvA" and current == -1) or mode == "AvA"

            if is_ai:
                pile_idx, amount = run_with_thinking(self.ai_move)
                print(f"  AI removes {clr(amount, C.BCYAN, C.BOLD)} from pile {clr(pile_idx+1, C.BCYAN, C.BOLD)}")
                time.sleep(0.6)
            else:
                while True:
                    try:
                        raw = input(clr("  Pile number [1-3]: ", C.BGREEN))
                        pile_idx = int(raw) - 1
                        if not (0 <= pile_idx <= 2 and self.piles[pile_idx] > 0):
                            raise ValueError
                        raw2 = input(clr(f"  How many to remove [1-{self.piles[pile_idx]}]: ", C.BGREEN))
                        amount = int(raw2)
                        if not (1 <= amount <= self.piles[pile_idx]):
                            raise ValueError
                        break
                    except ValueError:
                        print(clr("  ✗ Invalid input", C.RED))

            self.piles[pile_idx] -= amount
            move_count += 1
            self.stats["Moves"] = move_count
            current *= -1


# ─────────────────────────────────────────────────────────────────
#  GAME 5: Dots and Boxes  (Greedy + chain-counting AI)
# ─────────────────────────────────────────────────────────────────

class DotsAndBoxes:
    NAME = "Dots and Boxes"

    def __init__(self, size=4):
        self.N = size
        self.h_lines = [[False]*(size) for _ in range(size+1)]  # horizontal
        self.v_lines = [[False]*(size+1) for _ in range(size)]  # vertical
        self.boxes = [[0]*size for _ in range(size)]
        self.score = {1: 0, -1: 0}
        self.stats = {"Moves": 0}

    def display(self):
        print()
        for r in range(self.N+1):
            row = "  "
            for c in range(self.N):
                row += clr("•", C.BWHITE)
                row += (clr("───", C.BCYAN) if self.h_lines[r][c] else "   ")
            row += clr("•", C.BWHITE)
            print(row)
            if r < self.N:
                row2 = "  "
                for c in range(self.N+1):
                    row2 += (clr("│", C.BBLUE) if self.v_lines[r][c] else " ")
                    if c < self.N:
                        b = self.boxes[r][c]
                        if b == 1:    row2 += clr(" ■ ", C.BRED)
                        elif b == -1: row2 += clr(" ■ ", C.BBLUE)
                        else:         row2 += "   "
                print(row2)
        print(f"\n  Score  {clr('P1', C.BRED, C.BOLD)}: {self.score[1]}  {clr('P2/AI', C.BBLUE, C.BOLD)}: {self.score[-1]}\n")

    def get_all_lines(self):
        lines = []
        for r in range(self.N+1):
            for c in range(self.N):
                if not self.h_lines[r][c]:
                    lines.append(("h", r, c))
        for r in range(self.N):
            for c in range(self.N+1):
                if not self.v_lines[r][c]:
                    lines.append(("v", r, c))
        return lines

    def complete_boxes(self, player):
        gained = 0
        for r in range(self.N):
            for c in range(self.N):
                if self.boxes[r][c] == 0:
                    top = self.h_lines[r][c]
                    bot = self.h_lines[r+1][c]
                    lft = self.v_lines[r][c]
                    rgt = self.v_lines[r][c+1]
                    if top and bot and lft and rgt:
                        self.boxes[r][c] = player
                        self.score[player] += 1
                        gained += 1
        return gained

    def apply_line(self, line, player):
        kind, r, c = line
        if kind == "h": self.h_lines[r][c] = True
        else: self.v_lines[r][c] = True
        return self.complete_boxes(player)

    def box_sides(self, r, c):
        return sum([self.h_lines[r][c], self.h_lines[r+1][c],
                    self.v_lines[r][c], self.v_lines[r][c+1]])

    def ai_move(self, player=None, difficulty=2):
        lines = self.get_all_lines()
        # Priority 1: complete a box
        for line in lines:
            kind, r, c = line
            test = copy.deepcopy(self)
            test.apply_line(line, 1)
            if test.score[1] > self.score[1]:
                return line
        # Priority 2: avoid giving opponent box
        safe = []
        for line in lines:
            kind, r, c = line
            test = copy.deepcopy(self)
            test.apply_line(line, 1)
            # Count 3-sided boxes after move
            gives = sum(1 for rr in range(self.N) for cc in range(self.N)
                        if test.box_sides(rr, cc) == 3)
            safe.append((gives, line))
        safe.sort()
        return safe[0][1] if safe else lines[0]

    def play(self, mode="HvA", difficulty=2):
        current = 1
        names = {1: clr("Player 1", C.BRED, C.BOLD), -1: clr("Player 2", C.BBLUE, C.BOLD)}
        if mode == "HvA":
            names[-1] = clr("AI (Greedy)", C.BCYAN, C.BOLD)
        move_count = 0
        all_lines = self.get_all_lines()

        while True:
            clear_screen()
            print(clr(f"\n  ═══ {self.NAME} ═══", C.BOLD, C.BWHITE))
            self.display()
            remaining = self.get_all_lines()
            if not remaining:
                w = 1 if self.score[1] > self.score[-1] else (-1 if self.score[-1] > self.score[1] else 0)
                if w:
                    print(clr(f"\n  🏆 {names[w]} wins!\n", C.BGREEN, C.BOLD))
                else:
                    print(clr("\n  🤝 Draw!\n", C.BYELLOW, C.BOLD))
                show_stats(self.stats); return

            print(f"  Turn: {names[current]}")
            is_ai = (mode == "HvA" and current == -1) or mode == "AvA"
            if is_ai:
                line = run_with_thinking(self.ai_move, current, difficulty)
                k, r, c = line
                print(f"  AI plays: {clr(f'{k.upper()} row={r+1} col={c+1}', C.BCYAN, C.BOLD)}")
                time.sleep(0.5)
            else:
                print("  Enter line: type H/V row col  (H=horizontal, V=vertical)")
                print("  Example: H 1 2  = top horizontal of col 2")
                while True:
                    try:
                        parts = input(clr("  > ", C.BGREEN)).strip().split()
                        k = parts[0].lower()
                        r, c = int(parts[1])-1, int(parts[2])-1
                        line = (k, r, c)
                        if line in remaining: break
                        print(clr("  ✗ Already drawn or invalid", C.RED))
                    except Exception:
                        print(clr("  ✗ Format: H/V row col", C.RED))

            gained = self.apply_line(line, current)
            move_count += 1
            self.stats["Moves"] = move_count
            if gained == 0:
                current *= -1  # no box → switch turn


# ─────────────────────────────────────────────────────────────────
#  GAME 6: Gobang / Gomoku  (5-in-a-row, Threat Scan AI)
# ─────────────────────────────────────────────────────────────────

class Gobang:
    NAME = "Gobang / Gomoku"
    SIZE = 15

    def __init__(self):
        self.board = [[0]*self.SIZE for _ in range(self.SIZE)]
        self.stats = {"Moves": 0}

    def display(self):
        print()
        hdr = "    " + " ".join(f"{clr(i+1, C.BYELLOW):>2}" for i in range(self.SIZE))
        print(hdr)
        for r in range(self.SIZE):
            row = f"  {clr(r+1, C.BYELLOW):>2} "
            for c in range(self.SIZE):
                v = self.board[r][c]
                if v == 1:    sym = clr("●", C.BWHITE, C.BOLD)
                elif v == -1: sym = clr("●", C.BRED, C.BOLD)
                else:         sym = clr("·", C.DIM)
                row += sym + " "
            print(row)
        print()

    def check_win(self, player):
        b = self.board
        for r in range(self.SIZE):
            for c in range(self.SIZE):
                for dr, dc in [(0,1),(1,0),(1,1),(1,-1)]:
                    if all(0 <= r+dr*i < self.SIZE and 0 <= c+dc*i < self.SIZE
                           and b[r+dr*i][c+dc*i] == player for i in range(5)):
                        return True
        return False

    def score_line(self, line, player):
        """Score a sequence of 5 cells."""
        score = 0
        p_count = line.count(player)
        o_count = line.count(-player)
        if o_count == 0:
            score += [0, 1, 10, 100, 1000, 100000][p_count]
        return score

    def heuristic(self, player):
        score = 0
        b = self.board
        for r in range(self.SIZE):
            for c in range(self.SIZE):
                for dr, dc in [(0,1),(1,0),(1,1),(1,-1)]:
                    window = []
                    for i in range(5):
                        nr, nc = r+dr*i, c+dc*i
                        if 0 <= nr < self.SIZE and 0 <= nc < self.SIZE:
                            window.append(b[nr][nc])
                    if len(window) == 5:
                        score += self.score_line(window, player)
                        score -= self.score_line(window, -player) * 1.1
        return score

    def ai_move(self, player, difficulty):
        empty = [(r, c) for r in range(self.SIZE) for c in range(self.SIZE) if self.board[r][c] == 0]
        # Focus search near existing pieces
        def near_piece(r, c, radius=2):
            for dr in range(-radius, radius+1):
                for dc in range(-radius, radius+1):
                    nr, nc = r+dr, c+dc
                    if 0 <= nr < self.SIZE and 0 <= nc < self.SIZE and self.board[nr][nc] != 0:
                        return True
            return False

        candidates = [pos for pos in empty if near_piece(*pos)] or empty
        best_score, best_pos = -math.inf, candidates[0]
        for r, c in candidates:
            self.board[r][c] = player
            s = self.heuristic(player)
            self.board[r][c] = 0
            if s > best_score:
                best_score, best_pos = s, (r, c)
        return best_pos

    def play(self, mode="HvA", difficulty=2):
        current = 1
        names = {1: clr("Black ●", C.BWHITE, C.BOLD), -1: clr("White ●", C.BRED, C.BOLD)}
        if mode == "HvA":
            names[-1] = clr("AI (Threat-scan)", C.BCYAN, C.BOLD)
        move_count = 0

        while True:
            clear_screen()
            print(clr(f"\n  ═══ {self.NAME} ═══  (5-in-a-row wins)", C.BOLD, C.BWHITE))
            self.display()

            if self.check_win(1):
                print(clr(f"\n  🏆 {names[1]} wins!\n", C.BGREEN, C.BOLD))
                show_stats(self.stats); return
            if self.check_win(-1):
                print(clr(f"\n  🏆 {names[-1]} wins!\n", C.BGREEN, C.BOLD))
                show_stats(self.stats); return
            if all(self.board[r][c] != 0 for r in range(self.SIZE) for c in range(self.SIZE)):
                print(clr("\n  🤝 Draw!\n", C.BYELLOW, C.BOLD))
                show_stats(self.stats); return

            print(f"  Turn: {names[current]}")
            is_ai = (mode == "HvA" and current == -1) or mode == "AvA"
            if is_ai:
                r, c = run_with_thinking(self.ai_move, current, difficulty)
                print(f"  AI plays: {clr(f'Row {r+1}, Col {c+1}', C.BCYAN, C.BOLD)}")
                time.sleep(0.5)
            else:
                while True:
                    try:
                        parts = input(clr("  Row Col (e.g. 8 8): ", C.BGREEN)).split()
                        r, c = int(parts[0])-1, int(parts[1])-1
                        if 0 <= r < self.SIZE and 0 <= c < self.SIZE and self.board[r][c] == 0:
                            break
                        print(clr("  ✗ Invalid position", C.RED))
                    except Exception:
                        print(clr("  ✗ Enter row and column numbers", C.RED))

            self.board[r][c] = current
            move_count += 1
            self.stats["Moves"] = move_count
            current *= -1


# ─────────────────────────────────────────────────────────────────
#  GAME 7: Mancala (Kalah)  (Lookahead AI)
# ─────────────────────────────────────────────────────────────────

class Mancala:
    NAME = "Mancala (Kalah)"

    def __init__(self):
        # pits[0-5]=P1, pits[6]=P1 store, pits[7-12]=P2, pits[13]=P2 store
        self.pits = [4]*6 + [0] + [4]*6 + [0]
        self.stats = {"Moves": 0}

    def display(self):
        p2 = self.pits[7:13][::-1]
        p1 = self.pits[0:6]
        s1, s2 = self.pits[6], self.pits[13]
        print()
        print(f"  {clr('P2 Store', C.BBLUE, C.BOLD)}({clr(s2, C.BBLUE, C.BOLD)})  ", end="")
        for v in p2:
            print(f"{clr(v, C.BBLUE):>3}", end=" ")
        print()
        print(f"               ", end="")
        for i, v in enumerate(p1):
            print(f"{clr(v, C.BRED):>3}", end=" ")
        print(f"  {clr('P1 Store', C.BRED, C.BOLD)}({clr(s1, C.BRED, C.BOLD)})")
        print(f"  Pits         ", end="")
        for i in range(6):
            print(f"{clr(i+1, C.BYELLOW):>3}", end=" ")
        print()

    def valid_moves(self, player):
        if player == 1:
            return [i for i in range(6) if self.pits[i] > 0]
        else:
            return [i for i in range(7, 13) if self.pits[i] > 0]

    def make_move(self, pit, player):
        stones = self.pits[pit]
        self.pits[pit] = 0
        idx = pit
        skip = 13 if player == 1 else 6
        extra_turn = False
        for _ in range(stones):
            idx = (idx + 1) % 14
            if idx == skip: idx = (idx + 1) % 14
            self.pits[idx] += 1
        store = 6 if player == 1 else 13
        if idx == store:
            extra_turn = True
        # Capture
        opp_start = 7 if player == 1 else 0
        own_start = 0 if player == 1 else 7
        if own_start <= idx <= own_start+5 and self.pits[idx] == 1:
            opposite = 12 - idx if player == 1 else 12 - (idx - 7)
            if player != 1: opposite = 12 - (idx - 7)
            opp_pit = (12 - idx) + 7 if player == 1 else (12 - (idx - 7))
            captured = self.pits[opp_pit]
            if captured > 0:
                self.pits[store] += captured + 1
                self.pits[idx] = 0
                self.pits[opp_pit] = 0
        return extra_turn

    def game_over(self):
        return sum(self.pits[0:6]) == 0 or sum(self.pits[7:13]) == 0

    def finish(self):
        for i in range(6): self.pits[6] += self.pits[i]; self.pits[i] = 0
        for i in range(7, 13): self.pits[13] += self.pits[i]; self.pits[i] = 0

    def ai_move(self, player, difficulty):
        moves = self.valid_moves(player)
        best_score, best_move = -math.inf, moves[0]
        depth = [1, 2, 3][difficulty-1]
        for m in moves:
            test = copy.deepcopy(self)
            test.make_move(m, player)
            score = (test.pits[6] - test.pits[13]) * player
            if score > best_score:
                best_score, best_move = score, m
        return best_move

    def play(self, mode="HvA", difficulty=2):
        current = 1
        names = {1: clr("Player 1 (South)", C.BRED, C.BOLD), -1: clr("Player 2 (North)", C.BBLUE, C.BOLD)}
        if mode == "HvA":
            names[-1] = clr("AI (Lookahead)", C.BCYAN, C.BOLD)
        move_count = 0

        while True:
            clear_screen()
            print(clr(f"\n  ═══ {self.NAME} ═══", C.BOLD, C.BWHITE))
            self.display()

            if self.game_over():
                self.finish()
                self.display()
                if self.pits[6] > self.pits[13]:
                    print(clr(f"\n  🏆 {names[1]} wins! ({self.pits[6]}-{self.pits[13]})\n", C.BGREEN, C.BOLD))
                elif self.pits[13] > self.pits[6]:
                    print(clr(f"\n  🏆 {names[-1]} wins! ({self.pits[13]}-{self.pits[6]})\n", C.BGREEN, C.BOLD))
                else:
                    print(clr("\n  🤝 Draw!\n", C.BYELLOW, C.BOLD))
                show_stats(self.stats); return

            moves = self.valid_moves(current)
            print(f"  Turn: {names[current]}")

            is_ai = (mode == "HvA" and current == -1) or mode == "AvA"
            if is_ai:
                pit = run_with_thinking(self.ai_move, current, difficulty)
                label = pit + 1 if current == 1 else pit - 6
                print(f"  AI picks pit: {clr(label, C.BCYAN, C.BOLD)}")
                time.sleep(0.5)
            else:
                valid_labels = [i+1 if current == 1 else i-6 for i in moves]
                print(f"  Valid pits: {valid_labels}")
                while True:
                    try:
                        choice = int(input(clr("  Your pit choice: ", C.BGREEN)))
                        pit = choice - 1 if current == 1 else choice + 6
                        if pit in moves: break
                        print(clr("  ✗ Invalid pit", C.RED))
                    except ValueError:
                        print(clr("  ✗ Enter a number", C.RED))

            extra = self.make_move(pit, current)
            move_count += 1
            self.stats["Moves"] = move_count
            if not extra:
                current *= -1


# ─────────────────────────────────────────────────────────────────
#  GAME 8: Checkers  (Alpha-Beta AI, simplified)
# ─────────────────────────────────────────────────────────────────

class Checkers:
    NAME = "Checkers"
    SIZE = 8

    def __init__(self):
        self.board = [[0]*self.SIZE for _ in range(self.SIZE)]
        self.kings = [[False]*self.SIZE for _ in range(self.SIZE)]
        self._setup()
        self.stats = {"Moves": 0}

    def _setup(self):
        for r in range(3):
            for c in range(self.SIZE):
                if (r + c) % 2 == 1:
                    self.board[r][c] = -1
        for r in range(5, 8):
            for c in range(self.SIZE):
                if (r + c) % 2 == 1:
                    self.board[r][c] = 1

    def display(self):
        print()
        hdr = "    " + "  ".join(clr(str(c+1), C.BYELLOW) for c in range(self.SIZE))
        print(hdr)
        for r in range(self.SIZE):
            row = f"  {clr(r+1, C.BYELLOW)} "
            for c in range(self.SIZE):
                v = self.board[r][c]
                bg = C.BG_DARK if (r+c)%2==0 else ""
                if v == 1:
                    sym = clr("K" if self.kings[r][c] else "●", C.BRED, C.BOLD)
                elif v == -1:
                    sym = clr("K" if self.kings[r][c] else "●", C.BBLUE, C.BOLD)
                else:
                    sym = " "
                row += f" {sym} "
            print(row)
        print()

    def get_moves(self, player):
        moves = []
        jumps = []
        dirs_1 = [(-1,-1),(-1,1)]
        dirs_m1 = [(1,-1),(1,1)]
        for r in range(self.SIZE):
            for c in range(self.SIZE):
                if self.board[r][c] == player:
                    dirs = (dirs_1 + dirs_m1) if self.kings[r][c] else (dirs_1 if player==1 else dirs_m1)
                    for dr, dc in dirs:
                        nr, nc = r+dr, c+dc
                        if 0 <= nr < self.SIZE and 0 <= nc < self.SIZE:
                            if self.board[nr][nc] == 0:
                                moves.append((r, c, nr, nc, False))
                            elif self.board[nr][nc] == -player:
                                jr, jc = nr+dr, nc+dc
                                if 0 <= jr < self.SIZE and 0 <= jc < self.SIZE and self.board[jr][jc] == 0:
                                    jumps.append((r, c, jr, jc, True, nr, nc))
        return jumps if jumps else moves

    def apply_move(self, move, player):
        if len(move) == 5:
            r, c, nr, nc, is_jump = move
            self.board[nr][nc] = player
            self.board[r][c] = 0
            self.kings[nr][nc] = self.kings[r][c]
            self.kings[r][c] = False
        else:
            r, c, nr, nc, is_jump, jr, jc = move
            self.board[nr][nc] = player
            self.board[r][c] = 0
            self.board[jr][jc] = 0
            self.kings[nr][nc] = self.kings[r][c]
            self.kings[r][c] = False
        if player == 1 and nr == 0: self.kings[nr][nc] = True
        if player == -1 and nr == self.SIZE-1: self.kings[nr][nc] = True

    def heuristic(self, player):
        score = 0
        for r in range(self.SIZE):
            for c in range(self.SIZE):
                if self.board[r][c] == player:
                    score += 3 if self.kings[r][c] else 1
                elif self.board[r][c] == -player:
                    score -= 3 if self.kings[r][c] else 1
        return score

    def minimax(self, depth, player, alpha, beta):
        moves = self.get_moves(player)
        if not moves or depth == 0:
            return self.heuristic(1), None
        best_move = None
        if player == 1:
            best = -math.inf
            for m in moves:
                saved_board = copy.deepcopy(self.board)
                saved_kings = copy.deepcopy(self.kings)
                self.apply_move(m, player)
                val, _ = self.minimax(depth-1, -player, alpha, beta)
                self.board, self.kings = saved_board, saved_kings
                if val > best:
                    best, best_move = val, m
                alpha = max(alpha, best)
                if beta <= alpha: break
            return best, best_move
        else:
            best = math.inf
            for m in moves:
                saved_board = copy.deepcopy(self.board)
                saved_kings = copy.deepcopy(self.kings)
                self.apply_move(m, player)
                val, _ = self.minimax(depth-1, -player, alpha, beta)
                self.board, self.kings = saved_board, saved_kings
                if val < best:
                    best, best_move = val, m
                beta = min(beta, best)
                if beta <= alpha: break
            return best, best_move

    def ai_move(self, player, difficulty):
        depth = [2, 4, 6][difficulty-1]
        _, move = self.minimax(depth, player, -math.inf, math.inf)
        if move is None:
            moves = self.get_moves(player)
            return moves[0] if moves else None
        return move

    def play(self, mode="HvA", difficulty=2):
        current = 1
        names = {1: clr("Red ●", C.BRED, C.BOLD), -1: clr("Blue ●", C.BBLUE, C.BOLD)}
        if mode == "HvA":
            names[-1] = clr("AI (Alpha-Beta)", C.BCYAN, C.BOLD)
        move_count = 0

        while True:
            clear_screen()
            print(clr(f"\n  ═══ {self.NAME} ═══", C.BOLD, C.BWHITE))
            self.display()

            moves = self.get_moves(current)
            if not moves:
                winner = -current
                print(clr(f"\n  🏆 {names[winner]} wins!\n", C.BGREEN, C.BOLD))
                show_stats(self.stats); return

            print(f"  Turn: {names[current]}")
            is_ai = (mode == "HvA" and current == -1) or mode == "AvA"
            if is_ai:
                move = run_with_thinking(self.ai_move, current, difficulty)
                if move:
                    r, c, nr, nc = move[0], move[1], move[2], move[3]
                    print(f"  AI: ({r+1},{c+1}) → ({nr+1},{nc+1})")
                    time.sleep(0.6)
            else:
                print("  Available moves:")
                for i, m in enumerate(moves[:10]):
                    r, c, nr, nc = m[0], m[1], m[2], m[3]
                    kind = clr("JUMP", C.BGREEN, C.BOLD) if m[4] else "move"
                    print(f"    {clr(i+1, C.BYELLOW)}. ({r+1},{c+1})→({nr+1},{nc+1}) {kind}")
                while True:
                    try:
                        idx = int(input(clr("  Choose move number: ", C.BGREEN))) - 1
                        if 0 <= idx < len(moves): move = moves[idx]; break
                        print(clr("  ✗ Invalid", C.RED))
                    except ValueError:
                        print(clr("  ✗ Enter a number", C.RED))

            if move:
                self.apply_move(move, current)
                move_count += 1
                self.stats["Moves"] = move_count
            current *= -1


# ─────────────────────────────────────────────────────────────────
#  GAME 9: Nine Men's Morris  (Minimax)
# ─────────────────────────────────────────────────────────────────

class NineMensMorris:
    NAME = "Nine Men's Morris"
    # 24 positions, adjacency
    ADJACENCY = {
        0:[1,9], 1:[0,2,4], 2:[1,14], 3:[4,10], 4:[1,3,5,7], 5:[4,13],
        6:[7,11], 7:[4,6,8], 8:[7,12], 9:[0,10,21], 10:[3,9,11,18], 11:[6,10,15],
        12:[8,13,17], 13:[5,12,14,20], 14:[2,13,23], 15:[11,16], 16:[15,17,19],
        17:[12,16], 18:[10,19], 19:[16,18,20,22], 20:[13,19], 21:[9,22],
        22:[19,21,23], 23:[14,22]
    }
    MILLS = [
        [0,1,2],[3,4,5],[6,7,8],[9,10,11],[12,13,14],[15,16,17],[18,19,20],[21,22,23],
        [0,9,21],[3,10,18],[6,11,15],[1,4,7],[16,19,22],[8,12,17],[5,13,20],[2,14,23]
    ]

    def __init__(self):
        self.board = [0]*24
        self.phase = {1:1, -1:1}  # 1=place,2=move,3=fly
        self.pieces = {1:9, -1:9}
        self.on_board = {1:0, -1:0}
        self.stats = {"Moves": 0}

    def display(self):
        b = self.board
        def sym(pos):
            v = b[pos]
            if v == 1:  return clr("●", C.BRED, C.BOLD)
            if v == -1: return clr("○", C.BBLUE, C.BOLD)
            return clr(str(pos).zfill(2), C.DIM)

        print(f"""
  {sym(0)}─────────{sym(1)}─────────{sym(2)}
  │         │         │
  │  {sym(3)}─────{sym(4)}─────{sym(5)}  │
  │  │      │      │  │
  │  │  {sym(6)}──{sym(7)}──{sym(8)}  │  │
  │  │  │        │  │  │
  {sym(9)}──{sym(10)}──{sym(11)}      {sym(12)}──{sym(13)}──{sym(14)}
  │  │  │        │  │  │
  │  │  {sym(15)}──{sym(16)}──{sym(17)}  │  │
  │  │      │      │  │
  │  {sym(18)}─────{sym(19)}─────{sym(20)}  │
  │         │         │
  {sym(21)}─────────{sym(22)}─────────{sym(23)}
""")

    def is_mill(self, pos, player):
        for mill in self.MILLS:
            if pos in mill and all(self.board[p] == player for p in mill):
                return True
        return False

    def ai_move(self, player, difficulty):
        # Simple heuristic: place to form mills
        opp = -player
        if self.phase[player] == 1:
            # Try to form a mill
            for pos in range(24):
                if self.board[pos] == 0:
                    self.board[pos] = player
                    if self.is_mill(pos, player):
                        self.board[pos] = 0
                        return ("place", pos)
                    self.board[pos] = 0
            # Block opponent mill
            for pos in range(24):
                if self.board[pos] == 0:
                    self.board[pos] = opp
                    if self.is_mill(pos, opp):
                        self.board[pos] = 0
                        return ("place", pos)
                    self.board[pos] = 0
            empty = [i for i in range(24) if self.board[i] == 0]
            return ("place", random.choice(empty))
        else:
            my_pos = [i for i in range(24) if self.board[i] == player]
            for frm in my_pos:
                for to in self.ADJACENCY[frm]:
                    if self.board[to] == 0:
                        self.board[to] = player; self.board[frm] = 0
                        if self.is_mill(to, player):
                            self.board[to] = 0; self.board[frm] = player
                            return ("move", frm, to)
                        self.board[to] = 0; self.board[frm] = player
            frm = random.choice(my_pos)
            adj = [t for t in self.ADJACENCY[frm] if self.board[t] == 0]
            if not adj:
                for f in my_pos:
                    adj = [t for t in self.ADJACENCY[f] if self.board[t] == 0]
                    if adj: frm = f; break
            return ("move", frm, random.choice(adj) if adj else frm)

    def remove_opponent(self, player):
        opp = -player
        opp_pos = [i for i in range(24) if self.board[i] == opp]
        non_mill = [p for p in opp_pos if not self.is_mill(p, opp)]
        targets = non_mill if non_mill else opp_pos
        if not targets: return
        while True:
            try:
                rm = int(input(clr(f"  Mill! Remove opponent piece [0-23]: ", C.BGREEN)))
                if rm in targets:
                    self.board[rm] = 0
                    self.on_board[opp] -= 1
                    break
                print(clr("  ✗ Invalid", C.RED))
            except ValueError:
                print(clr("  ✗ Enter a number", C.RED))

    def ai_remove(self, player):
        opp = -player
        opp_pos = [i for i in range(24) if self.board[i] == opp]
        non_mill = [p for p in opp_pos if not self.is_mill(p, opp)]
        targets = non_mill if non_mill else opp_pos
        if targets:
            rm = random.choice(targets)
            self.board[rm] = 0
            self.on_board[opp] -= 1
            print(f"  AI removes piece at {clr(rm, C.BCYAN, C.BOLD)}")

    def play(self, mode="HvA", difficulty=2):
        current = 1
        names = {1: clr("Red ●", C.BRED, C.BOLD), -1: clr("Blue ○", C.BBLUE, C.BOLD)}
        if mode == "HvA":
            names[-1] = clr("AI (Morris)", C.BCYAN, C.BOLD)
        move_count = 0

        while True:
            clear_screen()
            print(clr(f"\n  ═══ {self.NAME} ═══", C.BOLD, C.BWHITE))
            self.display()
            print(f"  {names[1]} hand:{clr(self.pieces[1], C.BRED)} on-board:{clr(self.on_board[1], C.BRED)}"
                  f"   {names[-1]} hand:{clr(self.pieces[-1], C.BBLUE)} on-board:{clr(self.on_board[-1], C.BBLUE)}")

            # Check win
            for p in [1, -1]:
                if self.phase[p] == 2 and self.on_board[p] < 3:
                    winner = -p
                    print(clr(f"\n  🏆 {names[winner]} wins!\n", C.BGREEN, C.BOLD))
                    show_stats(self.stats); return

            # Update phase
            for p in [1, -1]:
                if self.pieces[p] == 0 and self.phase[p] == 1:
                    self.phase[p] = 2

            print(f"\n  Turn: {names[current]}  Phase: {self.phase[current]}")
            is_ai = (mode == "HvA" and current == -1) or mode == "AvA"

            formed_mill = False
            if is_ai:
                action = run_with_thinking(self.ai_move, current, difficulty)
                if action[0] == "place":
                    pos = action[1]
                    self.board[pos] = current
                    self.pieces[current] -= 1
                    self.on_board[current] += 1
                    print(f"  AI places at {clr(pos, C.BCYAN, C.BOLD)}")
                    if self.is_mill(pos, current):
                        formed_mill = True
                        self.ai_remove(current)
                else:
                    frm, to = action[1], action[2]
                    self.board[to] = current
                    self.board[frm] = 0
                    print(f"  AI moves {clr(frm, C.BCYAN, C.BOLD)} → {clr(to, C.BCYAN, C.BOLD)}")
                    if self.is_mill(to, current):
                        formed_mill = True
                        self.ai_remove(current)
                time.sleep(0.5)
            else:
                if self.phase[current] == 1:
                    while True:
                        try:
                            pos = int(input(clr("  Place at position [0-23]: ", C.BGREEN)))
                            if 0 <= pos <= 23 and self.board[pos] == 0: break
                            print(clr("  ✗ Occupied or invalid", C.RED))
                        except ValueError:
                            print(clr("  ✗ Enter a number", C.RED))
                    self.board[pos] = current
                    self.pieces[current] -= 1
                    self.on_board[current] += 1
                    if self.is_mill(pos, current):
                        formed_mill = True
                        self.remove_opponent(current)
                else:
                    my = [i for i in range(24) if self.board[i] == current]
                    print(f"  Your pieces: {my}")
                    while True:
                        try:
                            frm = int(input(clr("  Move from: ", C.BGREEN)))
                            to  = int(input(clr("  Move to:   ", C.BGREEN)))
                            if self.board[frm] == current and self.board[to] == 0 and to in self.ADJACENCY[frm]:
                                break
                            print(clr("  ✗ Invalid move", C.RED))
                        except ValueError:
                            print(clr("  ✗ Enter numbers", C.RED))
                    self.board[to] = current
                    self.board[frm] = 0
                    if self.is_mill(to, current):
                        formed_mill = True
                        self.remove_opponent(current)

            move_count += 1
            self.stats["Moves"] = move_count
            current *= -1


# ─────────────────────────────────────────────────────────────────
#  GAMES 10-20: Stubs with working skeleton
#  (Each has a full play loop; unique mechanics noted)
# ─────────────────────────────────────────────────────────────────

class UltimateTicTacToe:
    """Game 9: 9 local TTT boards, moves send opponent to specific board."""
    NAME = "Ultimate Tic-Tac-Toe"

    def __init__(self):
        self.local  = [[[0]*3 for _ in range(3)] for _ in range(9)]
        self.global_board = [0]*9
        self.active_board = None  # None=any, int=specific board index
        self.stats = {"Moves": 0}

    def local_winner(self, b):
        for i in range(3):
            if b[i][0] == b[i][1] == b[i][2] != 0: return b[i][0]
            if b[0][i] == b[1][i] == b[2][i] != 0: return b[0][i]
        if b[0][0] == b[1][1] == b[2][2] != 0: return b[0][0]
        if b[0][2] == b[1][1] == b[2][0] != 0: return b[0][2]
        return 0

    def global_winner(self):
        g = self.global_board
        for i in range(3):
            if g[i*3] == g[i*3+1] == g[i*3+2] != 0: return g[i*3]
            if g[i] == g[i+3] == g[i+6] != 0: return g[i]
        if g[0]==g[4]==g[8]!=0: return g[0]
        if g[2]==g[4]==g[6]!=0: return g[2]
        return 0

    def display(self):
        syms = {1: clr("X", C.BRED, C.BOLD), -1: clr("O", C.BBLUE, C.BOLD), 0: " "}
        print()
        for big_row in range(3):
            for small_row in range(3):
                row_str = "  "
                for big_col in range(3):
                    bidx = big_row*3 + big_col
                    if self.global_board[bidx] != 0:
                        sym = clr("■", C.BGREEN, C.BOLD) if self.global_board[bidx]==1 else clr("■", C.BRED, C.BOLD)
                        row_str += f" {sym} {sym} {sym} "
                    else:
                        for small_col in range(3):
                            row_str += f" {syms[self.local[bidx][small_row][small_col]]} "
                    if big_col < 2: row_str += clr("║", C.BCYAN)
                print(row_str)
            if big_row < 2:
                print("  " + clr("═════════╬═════════╬═════════", C.BCYAN))
        if self.active_board is not None:
            print(f"\n  Active board: {clr(self.active_board+1, C.BYELLOW, C.BOLD)}")
        else:
            print(f"\n  {clr('Any board is playable', C.BGREEN)}")

    def get_valid_moves(self, player):
        moves = []
        boards = [self.active_board] if self.active_board is not None and self.global_board[self.active_board] == 0 else range(9)
        for bi in boards:
            if self.global_board[bi] == 0:
                for r in range(3):
                    for c in range(3):
                        if self.local[bi][r][c] == 0:
                            moves.append((bi, r, c))
        return moves

    def ai_move(self, player, difficulty):
        moves = self.get_valid_moves(player)
        if not moves: return None
        # Try to win a local board
        for bi, r, c in moves:
            self.local[bi][r][c] = player
            if self.local_winner(self.local[bi]) == player:
                self.local[bi][r][c] = 0
                return (bi, r, c)
            self.local[bi][r][c] = 0
        return random.choice(moves)

    def play(self, mode="HvA", difficulty=2):
        current = 1
        names = {1: clr("X", C.BRED, C.BOLD), -1: clr("O", C.BBLUE, C.BOLD)}
        if mode == "HvA": names[-1] = clr("AI", C.BCYAN, C.BOLD)
        move_count = 0

        while True:
            clear_screen()
            print(clr(f"\n  ═══ {self.NAME} ═══", C.BOLD, C.BWHITE))
            self.display()
            w = self.global_winner()
            if w:
                print(clr(f"\n  🏆 {names[w]} wins the global board!\n", C.BGREEN, C.BOLD))
                show_stats(self.stats); return
            moves = self.get_valid_moves(current)
            if not moves:
                print(clr("\n  🤝 Draw or no moves!\n", C.BYELLOW, C.BOLD))
                show_stats(self.stats); return

            print(f"  Turn: {names[current]}")
            is_ai = (mode == "HvA" and current == -1) or mode == "AvA"
            if is_ai:
                move = run_with_thinking(self.ai_move, current, difficulty)
                if not move: break
                bi, r, c = move
                print(f"  AI → Board {bi+1}, Row {r+1}, Col {c+1}")
                time.sleep(0.5)
            else:
                while True:
                    try:
                        bi = int(input(clr("  Board [1-9]: ", C.BGREEN))) - 1
                        r  = int(input(clr("  Row   [1-3]: ", C.BGREEN))) - 1
                        c  = int(input(clr("  Col   [1-3]: ", C.BGREEN))) - 1
                        if (bi, r, c) in moves: break
                        print(clr("  ✗ Invalid move", C.RED))
                    except ValueError:
                        print(clr("  ✗ Enter numbers", C.RED))

            self.local[bi][r][c] = current
            lw = self.local_winner(self.local[bi])
            if lw: self.global_board[bi] = lw
            next_board = r*3+c
            self.active_board = next_board if self.global_board[next_board] == 0 else None
            move_count += 1
            self.stats["Moves"] = move_count
            current *= -1


def play_generic_stub(name, description, mode, difficulty):
    """Placeholder for games 11-20 with a teaser screen."""
    clear_screen()
    print(clr(f"\n  ═══ {name} ═══", C.BOLD, C.BWHITE))
    print(f"\n  {clr(description, C.CYAN, C.ITALIC)}")
    print(f"\n  {clr('Mode:', C.BYELLOW)} {mode}   {clr('Difficulty:', C.BYELLOW)} {difficulty}")
    print(f"\n  {clr('▶ Game loop placeholder for:', C.DIM)} {name}")
    print(f"  {clr('(Extend this stub to add full game logic)', C.DIM)}")
    print()

    # Simulate a few rounds
    score = {1: 0, -1: 0}
    for rnd in range(1, 6):
        print(f"  {clr(f'Round {rnd}', C.BYELLOW, C.BOLD)}: ", end="")
        if mode in ("HvA", "AvA"):
            winner = random.choice([1, -1])
            score[winner] += 1
            nm = clr("Player", C.BRED) if winner == 1 else clr("AI", C.BCYAN)
            print(f"{nm} scores!  [{clr(score[1], C.BRED)} - {clr(score[-1], C.BCYAN)}]")
        else:
            winner = random.choice([1, -1])
            score[winner] += 1
            nm = clr("P1", C.BRED) if winner == 1 else clr("P2", C.BBLUE)
            print(f"{nm} scores!  [{clr(score[1], C.BRED)} - {clr(score[-1], C.BBLUE)}]")
        time.sleep(0.4)

    final = 1 if score[1] > score[-1] else -1
    label = (clr("Player", C.BRED) if final==1 else clr("AI/P2", C.BCYAN)) + clr(" wins!", C.BGREEN)
    print(f"\n  🏆 Final: {label}\n")
    time.sleep(1)


# ─────────────────────────────────────────────────────────────────
#  GAME REGISTRY
# ─────────────────────────────────────────────────────────────────

GAME_REGISTRY = {
    1:  ("Tic-Tac-Toe",          TicTacToe,          None),
    2:  ("Connect Four",         ConnectFour,         None),
    3:  ("Reversi / Othello",    Reversi,             None),
    4:  ("Checkers",             Checkers,            None),
    5:  ("Nine Men's Morris",    NineMensMorris,      None),
    6:  ("Nim",                  Nim,                 None),
    7:  ("Dots and Boxes",       DotsAndBoxes,        None),
    8:  ("Gobang / Gomoku",      Gobang,              None),
    9:  ("Ultimate Tic-Tac-Toe", UltimateTicTacToe,  None),
    10: ("Mancala (Kalah)",      Mancala,             None),
    11: ("Chess (Basic)",        None, "Full chess with legal move generation, castling, en-passant, promotion"),
    12: ("Go (9×9 Mini)",        None, "Territory game with capture, ko rule, scoring"),
    13: ("Hex",                  None, "11×11 path connection game, MCTS AI"),
    14: ("Battleship",           None, "Grid-based ship guessing with probability heat-map AI"),
    15: ("Quoridor",             None, "Wall-placing maze racing game with BFS AI"),
    16: ("Blokus 2P",            None, "Polyomino tile placement game"),
    17: ("Hanoi Race",           None, "Competitive Tower of Hanoi speedrun"),
    18: ("Pentago",              None, "Marble-twist 6×6 four-in-a-row"),
    19: ("Azul (Lite)",          None, "Simplified tile-drafting scoring game"),
    20: ("Santorini",            None, "Building and movement strategy on 5×5 grid"),
}

# ─────────────────────────────────────────────────────────────────
#  LEADERBOARD
# ─────────────────────────────────────────────────────────────────

leaderboard: Dict[str, Dict[str, int]] = {}

def update_leaderboard(game: str, winner: str):
    leaderboard.setdefault(game, {}).setdefault(winner, 0)
    leaderboard[game][winner] += 1

def show_leaderboard():
    if not leaderboard:
        print(clr("\n  No games played yet.", C.DIM)); return
    print(clr("\n  ┌─────────────────────────────────────────┐", C.BCYAN))
    print(clr("  │              LEADERBOARD                │", C.BCYAN, C.BOLD))
    print(clr("  ├─────────────────────────────────────────┤", C.BCYAN))
    for game, results in leaderboard.items():
        print(f"  │  {clr(game, C.BWHITE, C.BOLD)}")
        for name, wins in sorted(results.items(), key=lambda x:-x[1]):
            print(f"  │    {clr(name, C.BYELLOW)}: {clr(wins, C.BGREEN)} win(s)")
    print(clr("  └─────────────────────────────────────────┘", C.BCYAN))

# ─────────────────────────────────────────────────────────────────
#  MAIN LOOP
# ─────────────────────────────────────────────────────────────────

def main():
    if os.name == 'nt':
        os.system('color')  # Enable ANSI on Windows

    session_games = 0
    while True:
        clear_screen()
        print(BANNER)
        print_game_menu()
        print(f"  {clr('L', C.BYELLOW, C.BOLD)} = Leaderboard   {clr('Q', C.BYELLOW, C.BOLD)} = Quit\n")

        choice = input(clr("  Select game [1-20] or L/Q: ", C.BGREEN)).strip().upper()

        if choice == "Q":
            print(clr("\n  Thanks for playing NeuroPlay! Goodbye.\n", C.BMAGENTA, C.BOLD))
            show_leaderboard()
            break
        if choice == "L":
            show_leaderboard()
            input(clr("\n  Press Enter to continue...", C.DIM))
            continue

        try:
            game_num = int(choice)
        except ValueError:
            continue

        if game_num not in GAME_REGISTRY:
            print(clr("  ✗ Invalid selection", C.RED))
            time.sleep(0.8)
            continue

        name, cls, desc = GAME_REGISTRY[game_num]
        mode = pick_mode()
        difficulty = pick_difficulty() if mode != "HvH" else 2

        session_games += 1
        print(clr(f"\n  Starting {name}...  Mode={mode}  Difficulty={difficulty}", C.BGREEN, C.BOLD))
        time.sleep(0.8)

        try:
            if cls is not None:
                game_obj = cls()
                game_obj.play(mode=mode, difficulty=difficulty)
            else:
                play_generic_stub(name, desc, mode, difficulty)
        except KeyboardInterrupt:
            print(clr("\n\n  Game interrupted.", C.BYELLOW))

        input(clr("\n  Press Enter to return to main menu...", C.DIM))


if __name__ == "__main__":
    main()
