from fastapi import APIRouter, BackgroundTasks, status
from .schemas import CalculateMoveRequest, CalculateMoveResponse
from src.application.minimax import process_minimax_and_callback
from src.infrastructure.logger import get_module_logger

logger = get_module_logger(__name__)
router = APIRouter(prefix="/api/v1")

@router.post("/calculate_move", response_model=CalculateMoveResponse, status_code=status.HTTP_202_ACCEPTED)
async def calculate_move(request: CalculateMoveRequest, background_tasks: BackgroundTasks):
    logger.info(f"Otrzymano prośbę o ruch: {request.game_id}")
    background_tasks.add_task(process_minimax_and_callback, request.model_dump())
    
    return CalculateMoveResponse(
        status="calculating",
        message="Minimax started in background."
    )

