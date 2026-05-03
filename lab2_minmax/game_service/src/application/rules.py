from src.domain.board import Board
from src.domain.game_state import GameState
from typing import List, Tuple, Optional

class Rules:
    @staticmethod
    def get_legal_moves(state: GameState, player: str) -> List[Tuple[int, int, int, int]]:
        moves = []
        board = state.board
        direction = 1 if player == 'W' else -1
        
        for r in range(board.rows):
            for c in range(board.cols):
                if board.get_piece(r, c) == player:
                    to_r = r + direction
                    if 0 <= to_r < board.rows:
                        if board.get_piece(to_r, c) == '_':
                            moves.append((r, c, to_r, c))
                        
                        for dc in [-1, 1]:
                            to_c = c + dc
                            if 0 <= to_c < board.cols:
                                target = board.get_piece(to_r, to_c)
                                opponent = 'B' if player == 'W' else 'W'
                                if target == '_' or target == opponent:
                                    moves.append((r, c, to_r, to_c))
        return moves

    @staticmethod
    def is_legal(state: GameState, player: str, from_r, from_c, to_r, to_c) -> bool:
        legal_moves = Rules.get_legal_moves(state, player)
        return (from_r, from_c, to_r, to_c) in legal_moves

    @staticmethod
    def check_victory(state: GameState) -> Optional[str]:
        for c in range(state.board.cols):
            if state.board.get_piece(state.board.rows - 1, c) == 'W':
                return 'W'
        
        for c in range(state.board.cols):
            if state.board.get_piece(0, c) == 'B':
                return 'B'
        
        w_exists = False
        b_exists = False
        for r in range(state.board.rows):
            for c in range(state.board.cols):
                p = state.board.get_piece(r, c)
                if p == 'W': w_exists = True
                if p == 'B': b_exists = True
        
        if not b_exists: return 'W'
        if not w_exists: return 'B'

        return None

    @staticmethod
    def apply_move(state: GameState, from_r, from_c, to_r, to_c):
        state.board.apply_move(from_r, from_c, to_r, to_c)
        
        winner = Rules.check_victory(state)
        if winner:
            state.set_winner(winner)
        else:
            state.switch_player()

