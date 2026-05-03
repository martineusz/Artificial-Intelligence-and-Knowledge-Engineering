from fastapi import APIRouter, BackgroundTasks, status, WebSocket, WebSocketDisconnect
from .schemas import AgentMoveRequest, WebhookResponse, StartGameRequest
from src.application.game_manager import game_manager
from src.infrastructure.logger import get_module_logger
from typing import Optional

logger = get_module_logger(__name__)
router = APIRouter(prefix="/api/v1")

class ConnectionManager:
    def __init__(self):
        self.active_connections: list[WebSocket] = []

    async def connect(self, websocket: WebSocket):
        await websocket.accept()
        self.active_connections.append(websocket)

    def disconnect(self, websocket: WebSocket):
        if websocket in self.active_connections:
            self.active_connections.remove(websocket)

    async def broadcast(self, message: dict):
        for connection in self.active_connections:
            try:
                await connection.send_json(message)
            except Exception:
                pass

manager = ConnectionManager()

def get_current_board_state():
    return {
        "board": game_manager.state.board.to_list(),
        "turn": game_manager.turn_number,
        "current_player": game_manager.state.current_player,
        "game_over": game_manager.state.game_over,
        "winner": game_manager.state.winner
    }

@router.websocket("/ws/board")
async def websocket_endpoint(websocket: WebSocket):
    await manager.connect(websocket)
    await websocket.send_json(get_current_board_state())
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        manager.disconnect(websocket)

@router.post("/start", response_model=WebhookResponse)
async def start_game(background_tasks: BackgroundTasks, payload: Optional[StartGameRequest] = None):
    background_tasks.add_task(game_manager.initialize_game_loop, payload)
    await manager.broadcast(get_current_board_state())
    return WebhookResponse(
        status="started",
        message="Nowa gra zainicjowana, pierwszy ruch w tle."
    )

@router.get("/heuristics")
async def get_available_heuristics():
    return game_manager.heuristics


@router.get("/board")

async def get_board():
    return get_current_board_state()

@router.post("/webhook/agent_move", response_model=WebhookResponse)
async def receive_agent_move(payload: AgentMoveRequest, background_tasks: BackgroundTasks):
    if payload.game_id != game_manager.current_game_id:
        logger.warning(f"Zignorowano ruch dla starej gry {payload.game_id} (Aktualna: {game_manager.current_game_id})")
        return WebhookResponse(
            status="ignored",
            message="Ruch dotyczy nieaktywnej partii."
        )

    logger.info(f"ODEBRANO RUCH od {payload.player_color} (H:{payload.metrics.heuristic_used})")
    
    success = game_manager.apply_agent_move(payload.move.model_dump())
    
    if success:
        await manager.broadcast(get_current_board_state())
        
        if game_manager.state.game_over:
            logger.info(f"GRA ZAKOŃCZONA. Zwycięzca: {game_manager.state.winner}")
            return WebhookResponse(
                status="finished",
                message=f"Gra zakończona, zwycięzca: {game_manager.state.winner}"
            )
        
        background_tasks.add_task(game_manager.request_next_move, payload.game_id)
        return WebhookResponse(
            status="received",
            message="Ruch zaakceptowany, prośba o ruch oponenta w tle."
        )
    else:
        return WebhookResponse(
            status="error",
            message="Ruch został odrzucony jako nielegalny."
        )

