import httpx
import asyncio
import time
import sys
from typing import List, Tuple, Optional
from src.domain.move_generator import MoveGenerator
from src.application.heuristics.strategies import get_heuristic, Heuristic
from src.infrastructure.logger import get_module_logger, get_metrics_logger

logger = get_module_logger(__name__)
metrics_logger = get_metrics_logger(__name__)

class MinimaxAgent:
    def __init__(self, heuristic: Heuristic):
        self.heuristic = heuristic
        self.nodes_visited = 0

    def minimax(self, board: List[List[str]], depth: int, alpha: int, beta: int, maximizing_player: bool, player: str) -> Tuple[int, Optional[Tuple[int, int, int, int]]]:
        self.nodes_visited += 1
        
        victory = MoveGenerator.check_victory(board)
        if victory == player: return 10000 + depth, None
        if victory and victory != player: return -10000 - depth, None
        
        if depth == 0:
            return self.heuristic.evaluate(board, player), None

        legal_moves = MoveGenerator.get_legal_moves(board, player if maximizing_player else ('B' if player == 'W' else 'W'))
        
        if not legal_moves:
            return self.heuristic.evaluate(board, player), None

        best_move = None
        if maximizing_player:
            max_eval = -float('inf')
            for move in legal_moves:
                new_board = MoveGenerator.apply_move(board, move)
                eval, _ = self.minimax(new_board, depth - 1, alpha, beta, False, player)
                if eval > max_eval:
                    max_eval = eval
                    best_move = move
                alpha = max(alpha, eval)
                if beta <= alpha: break
            return max_eval, best_move
        else:
            min_eval = float('inf')
            for move in legal_moves:
                new_board = MoveGenerator.apply_move(board, move)
                eval, _ = self.minimax(new_board, depth - 1, alpha, beta, True, player)
                if eval < min_eval:
                    min_eval = eval
                    best_move = move
                beta = min(beta, eval)
                if beta <= alpha: break
            return min_eval, best_move

async def process_minimax_and_callback(payload: dict):
    start_time = time.time()
    
    board = payload.get("board_state")
    player = payload.get("player_color")
    depth = payload.get("max_depth", 3)
    h_type = payload.get("heuristic_type", "aggressive")
    
    agent = MinimaxAgent(get_heuristic(h_type))
    
    _, best_move = agent.minimax(board, depth, -float('inf'), float('inf'), True, player)
    
    computation_time = int((time.time() - start_time) * 1000)
    
    if not best_move:
        logger.error("Nie znaleziono żadnego legalnego ruchu!")
        return

    callback_payload = {
        "game_id": payload.get("game_id"),
        "turn_number": payload.get("turn_number"),
        "player_color": player,
        "move": {
            "from_row": best_move[0],
            "from_col": best_move[1],
            "to_row": best_move[2],
            "to_col": best_move[3]
        },
        "metrics": {
            "nodes_visited": agent.nodes_visited,
            "computation_time_ms": computation_time,
            "heuristic_used": h_type
        }
    }
    
    metrics_logger.info(f"--- Statystyki ruchu dla {player} ---")
    metrics_logger.info(f"Odwiedzone węzły: {agent.nodes_visited}")
    metrics_logger.info(f"Czas obliczeń: {computation_time} ms")
    metrics_logger.info(f"Użyta heurystyka: {h_type}")
    
    callback_url = payload.get("callback_url")
    if callback_url:
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(callback_url, json=callback_payload, timeout=10.0)
                
                if response.status_code != 200:
                    logger.error(f"Arbiter zgłosił błąd ({response.status_code}): {response.text}")
                
                data = response.json()
                if data.get("status") == "error":
                    logger.error(f"Arbiter odrzucił ruch: {data.get('message')}")
                
            except Exception as e:
                logger.error(f"Błąd połączenia z Arbitrem na {callback_url}: {e}")

