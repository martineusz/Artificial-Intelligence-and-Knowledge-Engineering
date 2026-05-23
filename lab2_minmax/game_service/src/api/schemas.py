from pydantic import BaseModel
from typing import List, Optional

class Move(BaseModel):
    from_row: int
    from_col: int
    to_row: int
    to_col: int

class Metrics(BaseModel):
    nodes_visited: int
    computation_time_ms: int
    heuristic_used: str

class AgentMoveRequest(BaseModel):
    game_id: str
    turn_number: int
    player_color: str
    move: Move
    metrics: Metrics

class WebhookResponse(BaseModel):
    status: str
    message: str

class PlayerConfig(BaseModel):
    max_depth: int = 4
    heuristic_type: str = "aggressive"

class StartGameRequest(BaseModel):
    player_w: Optional[PlayerConfig] = None
    player_b: Optional[PlayerConfig] = None
    rows: int = 8
    cols: int = 8

