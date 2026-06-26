"""
MaterialMind AI - Conversation Schemas
"""
from typing import Optional, List, Any
from pydantic import BaseModel, ConfigDict


class ChatMessageRecordResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    role: str
    content: str
    referenced_materials: Optional[List[str]] = None
    created_at: Any


class ConversationSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    session_id: str
    title: str
    created_at: Any
    updated_at: Any
    message_count: int = 0
    last_message_preview: Optional[str] = None


class ConversationListResponse(BaseModel):
    total: int
    items: List[ConversationSummary]


class ConversationDetailResponse(BaseModel):
    id: int
    session_id: str
    title: str
    created_at: Any
    updated_at: Any
    messages: List[ChatMessageRecordResponse]


class ConversationCreateRequest(BaseModel):
    session_id: str
    title: Optional[str] = "New Conversation"


class ConversationRenameRequest(BaseModel):
    title: str
