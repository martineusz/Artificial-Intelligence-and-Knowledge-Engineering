from typing import List, Tuple, Optional

class MoveGenerator:
    @staticmethod
    def get_legal_moves(board: List[List[str]], player: str) -> List[Tuple[int, int, int, int]]:
        rows = len(board)
        cols = len(board[0])
        moves = []
        direction = 1 if player == 'W' else -1
        opponent = 'B' if player == 'W' else 'W'

        for r in range(rows):
            for c in range(cols):
                if board[r][c] == player:
                    to_r = r + direction
                    if 0 <= to_r < rows:
                        if board[to_r][c] == '_':
                            moves.append((r, c, to_r, c))
                        
                        for dc in [-1, 1]:
                            to_c = c + dc
                            if 0 <= to_c < cols:
                                target = board[to_r][to_c]
                                if target == '_' or target == opponent:
                                    moves.append((r, c, to_r, to_c))
        return moves

    @staticmethod
    def apply_move(board: List[List[str]], move: Tuple[int, int, int, int]) -> List[List[str]]:
        from_r, from_c, to_r, to_c = move
        new_board = [row[:] for row in board]
        piece = new_board[from_r][from_c]
        new_board[from_r][from_c] = '_'
        new_board[to_r][to_c] = piece
        return new_board

    @staticmethod
    def check_victory(board: List[List[str]]) -> Optional[str]:
        rows = len(board)
        cols = len(board[0])
        for c in range(cols):
            if board[rows-1][c] == 'W': return 'W'
        for c in range(cols):
            if board[0][c] == 'B': return 'B'
        
        w_exists = any('W' in row for row in board)
        b_exists = any('B' in row for row in board)
        if not b_exists: return 'W'
        if not w_exists: return 'B'
        
        return None

