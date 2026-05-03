from pydantic import BaseModel
from typing import List

class CalculateMoveRequest(BaseModel):
    game_id: str
    turn_number: int
    player_color: str
    max_depth: int
    heuristic_type: str
    board_state: List[List[str]]
    callback_url: str

class CalculateMoveResponse(BaseModel):
    status: str
    message: str
