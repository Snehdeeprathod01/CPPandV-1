"""Chatbot API — handles user queries with context-enriched LLM responses."""

from fastapi import APIRouter
from app.schemas import ChatRequest, ChatResponse
from app.services.chatbot_service import get_chat_response

router = APIRouter(prefix="/api/chat", tags=["Chatbot"])


@router.post("/", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Process a chatbot query with crime context enrichment."""
    result = await get_chat_response(
        message=request.message,
        conversation_history=[
            {"role": m.role, "content": m.content}
            for m in (request.conversation_history or [])
        ],
    )
    return ChatResponse(**result)
