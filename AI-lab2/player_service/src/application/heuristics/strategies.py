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
    # Constants for weight tuning
    # These values define the "personality" of your AI
    W_PIECE_COUNT = 100    # Importance of keeping your pieces alive
    W_PROGRESS    = 50     # Importance of moving toward the goal
    W_SUPPORT     = 15     # Importance of diagonal protection (chains)
    W_BLOCKING    = 20     # Importance of standing in front of an opponent
    W_WIN_THREAT  = 1000   # Massive bonus for being 1-2 moves from winning

    def evaluate(self, board: List[List[str]], player: str) -> int:
        rows = len(board)
        cols = len(board[0])
        opponent = 'B' if player == 'W' else 'W'
        score = 0

        for r in range(rows):
            for c in range(cols):
                cell = board[r][c]
                if cell == '.':
                    continue 
                
                # Determine multiplier (positive for player, negative for opponent)
                is_player = (cell == player)
                mult = 1 if is_player else -1
                
                # --- 1. Material Feature ---
                piece_score = self.W_PIECE_COUNT

                # --- 2. Progress Feature ---
                # How many steps has this piece taken from its home row?
                steps = r if cell == 'W' else (rows - 1 - r)
                # Using squares (steps**2) makes advanced pieces much more valuable
                piece_score += (steps ** 2) * self.W_PROGRESS

                # --- 3. Win Threat Feature ---
                # If a piece is very close to the end, it's a high priority
                if steps >= rows - 2:
                    piece_score += self.W_WIN_THREAT

                # --- 4. Support (Defensive Chains) ---
                # Checks if there is a friendly piece diagonally behind this one
                if self._is_supported(board, r, c, cell):
                    piece_score += self.W_SUPPORT

                # --- 5. Blocking Feature ---
                # Check if this piece is directly in front of an opponent piece
                if self._is_blocking(board, r, c, cell):
                    piece_score += self.W_BLOCKING

                score += (piece_score * mult)

        return score

    def _is_supported(self, board, r, c, color) -> bool:
        """Checks if a piece is protected diagonally from behind."""
        rows, cols = len(board), len(board[0])
        # Direction to look 'backwards'
        dr = -1 if color == 'W' else 1
        
        for dc in [-1, 1]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols:
                if board[nr][nc] == color:
                    return True
        return False

    def _is_blocking(self, board, r, c, color) -> bool:
        """Checks if this piece is directly in front of an opponent."""
        rows = len(board)
        # Direction an opponent of this color would be moving
        opp_dr = 1 if color == 'W' else -1
        nr = r + opp_dr
        
        if 0 <= nr < rows:
            # If the piece directly ahead is an opponent, we are blocking them
            opponent_color = 'B' if color == 'W' else 'W'
            if board[nr][c] == opponent_color:
                return True
        return False

# Update the factory function
def get_heuristic(h_type: str) -> Heuristic:
    if h_type == "aggressive": return DistanceHeuristic()
    if h_type == "defensive": return DefensiveHeuristic()
    if h_type == "weighted": return WeightedHeuristic() # Added here
    return PieceCountHeuristic()
