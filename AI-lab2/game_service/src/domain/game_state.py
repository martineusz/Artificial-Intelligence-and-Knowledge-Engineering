from typing import Optional
from .board import Board

class GameState:
    def __init__(self, rows: int = 8, cols: int = 8):
        self.board = Board(rows, cols)
        self.board.initialize_standard_breakthrough()
        self.current_player = 'W'
        self.winner = None
        self.game_over = False

    def switch_player(self):
        self.current_player = 'B' if self.current_player == 'W' else 'W'

    def set_winner(self, player: str):
        self.winner = player
        self.game_over = True

