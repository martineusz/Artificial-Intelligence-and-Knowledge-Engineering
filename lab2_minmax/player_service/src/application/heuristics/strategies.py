from abc import ABC, abstractmethod
from typing import List

class Heuristic(ABC):
    @abstractmethod
    def evaluate(self, board: List[List[str]], player: str) -> int:
        pass

class PieceCountHeuristic(Heuristic):
    def evaluate(self, board: List[List[str]], player: str) -> int:
        opponent = 'B' if player == 'W' else 'W'
        score = 0
        for row in board:
            for cell in row:
                if cell == player: score += 10
                elif cell == opponent: score -= 10
        return score

class DistanceHeuristic(Heuristic):
    def evaluate(self, board: List[List[str]], player: str) -> int:
        rows = len(board)
        cols = len(board[0])
        opponent = 'B' if player == 'W' else 'W'
        score = 0
        
        for r in range(rows):
            for c in range(cols):
                cell = board[r][c]
                if cell == player:
                    dist = r if player == 'W' else (rows-1-r)
                    score += 10 + dist * 5
                elif cell == opponent:
                    dist = (rows-1-r) if player == 'W' else r
                    score -= (10 + dist * 5)
        return score

class DefensiveHeuristic(Heuristic):
    def evaluate(self, board: List[List[str]], player: str) -> int:
        rows = len(board)
        cols = len(board[0])
        opponent = 'B' if player == 'W' else 'W'
        score = 0
        
        for r in range(rows):
            for c in range(cols):
                cell = board[r][c]
                if cell == player:
                    dist_from_base = (rows-1-r) if player == 'W' else r
                    score += 10 + dist_from_base * 2
                elif cell == opponent:
                    dist_to_our_base = r if player == 'W' else (rows-1-r)
                    score -= (20 + (rows - dist_to_our_base) * 10)
        return score

class WeightedHeuristic(Heuristic):

    def evaluate(self, board: List[List[str]], player: str) -> int:
        rows = len(board)
        cols = len(board[0])
        opponent = 'B' if player == 'W' else 'W'
        
        total_pieces = sum(1 for row in board for cell in row if cell in ['W', 'B'])
        
        num_piece_rows = 2 if rows >= 5 else 1
        initial_pieces = 2 * cols * num_piece_rows
        
        if total_pieces > initial_pieces * 0.75:
            w_piece_count = 120
            w_progress    = 30
            w_support     = 20
            w_blocking    = 25
            w_win_threat  = 1000
        elif total_pieces > initial_pieces * 0.375:
            w_piece_count = 100
            w_progress    = 50
            w_support     = 15
            w_blocking    = 20
            w_win_threat  = 1000
        else:
            w_piece_count = 60
            w_progress    = 80
            w_support     = 10
            w_blocking    = 10
            w_win_threat  = 2000

        score = 0

        for r in range(rows):
            for c in range(cols):
                cell = board[r][c]
                if cell == '.':
                    continue 
                
                is_player = (cell == player)
                mult = 1 if is_player else -1
                
                piece_score = w_piece_count

                steps = r if cell == 'W' else (rows - 1 - r)
                piece_score += (steps ** 2) * w_progress

                if steps >= rows - 2:
                    piece_score += w_win_threat

                if self._is_supported(board, r, c, cell):
                    piece_score += w_support

                if self._is_blocking(board, r, c, cell):
                    piece_score += w_blocking

                score += (piece_score * mult)

        return score

    def _is_supported(self, board, r, c, color) -> bool:
        rows, cols = len(board), len(board[0])
        dr = -1 if color == 'W' else 1
        
        for dc in [-1, 1]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                if board[nr][nc] == color:
                    return True
        return False

    def _is_blocking(self, board, r, c, color) -> bool:
        rows = len(board)
        opp_dr = 1 if color == 'W' else -1
        nr = r + opp_dr
        
        if 0 <= nr < rows:
            opponent_color = 'B' if color == 'W' else 'W'
            if board[nr][c] == opponent_color:
                return True
        return False

def get_heuristic(h_type: str) -> Heuristic:
    if h_type == "aggressive": return DistanceHeuristic()
    if h_type == "defensive": return DefensiveHeuristic()
    if h_type == "weighted": return WeightedHeuristic()
    return PieceCountHeuristic()
