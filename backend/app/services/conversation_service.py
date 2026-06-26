"""
MaterialMind AI - Conversation Service
Persists chat threads so they survive page refreshes and can be reopened,
and auto-generates a thread title from the first user message.
"""
import json
from typing import Optional, List
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.models.conversation import Conversation, ChatMessageRecord


def create_conversation(db: Session, session_id: str, title: str = "New Conversation") -> Conversation:
    conversation = Conversation(session_id=session_id, title=title)
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    return conversation


def get_conversation(db: Session, conversation_id: int) -> Optional[Conversation]:
    return db.query(Conversation).filter(Conversation.id == conversation_id).first()


def list_conversations(db: Session, session_id: str) -> List[dict]:
    """Returns conversation summaries ordered by most recently updated,
    each with a message count and a short preview of the last message."""
    conversations = (
        db.query(Conversation)
        .filter(Conversation.session_id == session_id)
        .order_by(Conversation.updated_at.desc())
        .all()
    )

    summaries = []
    for c in conversations:
        last_message = c.messages[-1] if c.messages else None
        preview = None
        if last_message:
            preview = last_message.content[:120]
        summaries.append({
            "id": c.id,
            "session_id": c.session_id,
            "title": c.title,
            "created_at": c.created_at,
            "updated_at": c.updated_at,
            "message_count": len(c.messages),
            "last_message_preview": preview,
        })
    return summaries


def add_message(
    db: Session,
    conversation_id: int,
    role: str,
    content: str,
    referenced_materials: Optional[List[str]] = None,
) -> ChatMessageRecord:
    message = ChatMessageRecord(
        conversation_id=conversation_id,
        role=role,
        content=content,
        referenced_materials=json.dumps(referenced_materials) if referenced_materials else None,
    )
    db.add(message)

    # Touch the conversation's updated_at so it sorts to the top of the list,
    # and auto-title it from the first user message if still using the default.
    conversation = get_conversation(db, conversation_id)
    if conversation:
        conversation.updated_at = func.now()
        if role == "user" and conversation.title == "New Conversation":
            conversation.title = content[:60] + ("…" if len(content) > 60 else "")

    db.commit()
    db.refresh(message)
    return message


def delete_conversation(db: Session, conversation_id: int) -> bool:
    conversation = get_conversation(db, conversation_id)
    if not conversation:
        return False
    db.delete(conversation)
    db.commit()
    return True
