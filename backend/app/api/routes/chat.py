"""
MaterialMind AI - Chat API Routes
"""
import json
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.chat import ChatRequest, ChatResponse
from app.schemas.conversation import (
    ConversationListResponse,
    ConversationDetailResponse,
    ChatMessageRecordResponse,
)
from app.services.ai_service import generate_chat_response
from app.services import conversation_service

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("", response_model=ChatResponse)
async def chat(payload: ChatRequest, db: Session = Depends(get_db)):
    conversation_id = payload.conversation_id
    if conversation_id is None:
        conversation = conversation_service.create_conversation(db, payload.session_id)
        conversation_id = conversation.id

    conversation_service.add_message(db, conversation_id, "user", payload.message)

    history = [h.model_dump() for h in payload.history] if payload.history else None
    result = await generate_chat_response(db, payload.message, history)

    conversation_service.add_message(
        db, conversation_id, "assistant", result["reply"], result["referenced_materials"]
    )

    return ChatResponse(
        reply=result["reply"],
        referenced_materials=result["referenced_materials"],
        suggested_actions=result["suggested_actions"],
        intent=result["intent"],
        conversation_id=conversation_id,
    )


@router.get("/conversations", response_model=ConversationListResponse)
def list_conversations(session_id: str = Query(...), db: Session = Depends(get_db)):
    summaries = conversation_service.list_conversations(db, session_id)
    return ConversationListResponse(total=len(summaries), items=summaries)


@router.get("/conversations/{conversation_id}", response_model=ConversationDetailResponse)
def get_conversation(conversation_id: int, db: Session = Depends(get_db)):
    conversation = conversation_service.get_conversation(db, conversation_id)
    if not conversation:
        raise HTTPException(status_code=404, detail="Conversation not found")

    messages = []
    for m in conversation.messages:
        ref_materials = json.loads(m.referenced_materials) if m.referenced_materials else None
        messages.append(
            ChatMessageRecordResponse(
                id=m.id, role=m.role, content=m.content,
                referenced_materials=ref_materials, created_at=m.created_at,
            )
        )

    return ConversationDetailResponse(
        id=conversation.id,
        session_id=conversation.session_id,
        title=conversation.title,
        created_at=conversation.created_at,
        updated_at=conversation.updated_at,
        messages=messages,
    )


@router.delete("/conversations/{conversation_id}", status_code=204)
def delete_conversation(conversation_id: int, db: Session = Depends(get_db)):
    deleted = conversation_service.delete_conversation(db, conversation_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return None
