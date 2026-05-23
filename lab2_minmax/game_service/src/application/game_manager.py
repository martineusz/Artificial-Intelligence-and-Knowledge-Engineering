import os
import json
import httpx
import asyncio
from typing import Optional
from src.domain.game_state import GameState
from src.application.rules import Rules
from src.infrastructure.logger import get_module_logger

logger = get_module_logger(__name__)

PLAYER_1_URL = os.getenv("PLAYER_1_URL", "http://localhost:8002")
PLAYER_2_URL = os.getenv("PLAYER_2_URL", "http://localhost:8003")

class GameManager:
    def __init__(self):
        self.state = GameState()
        self.turn_number = 1
        self.current_game_id: str = ""
        
        config_path = os.path.join(os.getcwd(), "config.json")
        try:
            with open(config_path, "r") as f:
                config_data = json.load(f)
                self.heuristics = config_data.get("heuristics", ["piece_count"])
                default_depth = config_data.get("default_max_depth", 4)
        except Exception as e:
            logger.warning(f"Nie udało się załadować config.json: {e}. Używam domyślnych wartości.")
            self.heuristics = ["piece_count", "aggressive", "defensive", "adaptive", "weighted"]
            default_depth = 4

        self.players = {
            "W": {"url": PLAYER_1_URL, "heuristic": "adaptive", "max_depth": default_depth},
            "B": {"url": PLAYER_2_URL, "heuristic": "aggressive", "max_depth": default_depth} 
        }

    async def initialize_game_loop(self, config = None, game_id: str = ""):
        rows = 8
        cols = 8
        if config:
            if hasattr(config, 'rows'): rows = config.rows
            if hasattr(config, 'cols'): cols = config.cols
            
        self.state = GameState(rows=rows, cols=cols)
        self.turn_number = 1
        self.current_game_id = game_id or f"game-{int(asyncio.get_event_loop().time())}"
        
        if config:
            if config.player_w:
                self.players["W"]["max_depth"] = min(config.player_w.max_depth, 6)
                self.players["W"]["heuristic"] = config.player_w.heuristic_type
            if config.player_b:
                self.players["B"]["max_depth"] = min(config.player_b.max_depth, 6)
                self.players["B"]["heuristic"] = config.player_b.heuristic_type
                
        logger.info(f"Rozpoczynanie nowej gry: {self.current_game_id} ({rows}x{cols}) (W: {self.players['W']}, B: {self.players['B']})")
        await self.request_next_move(self.current_game_id)

    async def request_next_move(self, game_id: str):
        if self.state.game_over:
            logger.info(f"Gra zakończona. Zwycięzca: {self.state.winner}")
            return
            
        if game_id != self.current_game_id:
            logger.warning(f"Ignorowanie prośby o ruch dla nieaktywnego ID gry: {game_id}")
            return

        current_color = self.state.current_player
        player_config = self.players[current_color]
        
        board_to_send = self.state.board.to_list()
        
        payload = {
            "game_id": game_id,
            "turn_number": self.turn_number,
            "player_color": current_color,
            "max_depth": player_config["max_depth"], 
            "heuristic_type": player_config["heuristic"],
            "board_state": board_to_send,
            "callback_url": "http://game_service:8001/api/v1/webhook/agent_move" 
        }
        
        target_url = f"{player_config['url']}/api/v1/calculate_move"
        logger.info(f"Tura {self.turn_number}. Prośba o ruch dla {current_color} do: {target_url} (depth: {player_config['max_depth']}, heuristic: {player_config['heuristic']})")
        
        async with httpx.AsyncClient() as client:
            try:
                response = await client.post(target_url, json=payload, timeout=10.0)
                if response.status_code != 202:
                    logger.error(f"Agent zwrócił błąd HTTP {response.status_code}: {response.text}")
            except httpx.ConnectError:
                logger.error(f"BŁĄD POŁĄCZENIA: Nie można połączyć się z Agentem na {target_url}. Upewnij się, że usługa działa.")
            except httpx.TimeoutException:
                logger.error(f"LIMIT CZASU: Agent na {target_url} nie odpowiedział w ciągu 10s (prawdopodobnie zbyt duża głębokość).")
            except Exception as e:
                logger.error(f"NIEOCZEKIWANY BŁĄD przy prośbie o ruch ({target_url}): {type(e).__name__}: {e}")


    def apply_agent_move(self, move_dict: dict) -> bool:
        from_r = move_dict['from_row']
        from_c = move_dict['from_col']
        to_r = move_dict['to_row']
        to_c = move_dict['to_col']
        
        player = self.state.current_player
        
        if Rules.is_legal(self.state, player, from_r, from_c, to_r, to_c):
            Rules.apply_move(self.state, from_r, from_c, to_r, to_c)
            self.turn_number += 1
            logger.info(f"Zastosowano ruch: ({from_r},{from_c}) -> ({to_r},{to_c})")
            return True
        else:
            logger.error(f"NIELEGALNY RUCH od {player}: ({from_r},{from_c}) -> ({to_r},{to_c})")
            return False

game_manager = GameManager()
