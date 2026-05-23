from typing import List

class Board:
    def __init__(self, rows: int = 8, cols: int = 8):
        self.rows = rows
        self.cols = cols
        self.grid = [['_' for _ in range(cols)] for _ in range(rows)]
        self.last_move_from = None
        self.last_move_to = None

    def initialize_standard_breakthrough(self):
        num_piece_rows = 2 if self.rows >= 5 else 1
        for r in range(num_piece_rows):
            for c in range(self.cols):
                self.grid[r][c] = 'W'
        for r in range(self.rows - num_piece_rows, self.rows):
            for c in range(self.cols):
                self.grid[r][c] = 'B'

    def get_piece(self, r: int, c: int) -> str:
        if 0 <= r < self.rows and 0 <= c < self.cols:
            return self.grid[r][c]
        return None

    def set_piece(self, r: int, c: int, piece: str):
        if 0 <= r < self.rows and 0 <= c < self.cols:
            self.grid[r][c] = piece

    def apply_move(self, from_r: int, from_c: int, to_r: int, to_c: int):
        piece = self.get_piece(from_r, from_c)
        self.set_piece(from_r, from_c, '_')
        self.set_piece(to_r, to_c, piece)
        self.last_move_from = (from_r, from_c)
        self.last_move_to = (to_r, to_c)

    def to_list(self) -> List[List[str]]:
        display_grid = [row[:] for row in self.grid]
        if self.last_move_from:
            r, c = self.last_move_from
            display_grid[r][c] = 'o'
        return display_grid

    def __str__(self):
        res = []
        grid_view = self.to_list()
        for row in grid_view:
            res.append(" ".join(row))
        return "\n".join(res)

