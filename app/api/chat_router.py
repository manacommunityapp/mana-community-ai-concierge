from fastapi import APIRouter, Depends
from app.schemas.chat_schema import ChatRequest, ChatResponse
from app.core.response_generator import ConciergeBrain
from app.security import require_service_auth

router = APIRouter(
    prefix="/api/v1/ai",
    tags=["AI Concierge"],
    dependencies=[Depends(require_service_auth)],
)

@router.post("/chat", response_model=ChatResponse)
async def chat_with_concierge(req: ChatRequest):
    result = await ConciergeBrain.process_chat(
        resident_id=req.resident_id,
        unit_number=req.unit_number,
        community_id=req.community_id,
        message=req.message,
        history=req.conversation_history
    )
    return ChatResponse(**result)
