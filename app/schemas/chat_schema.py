from pydantic import BaseModel, Field
from typing import List, Optional, Dict, Any
from datetime import datetime

class ChatMessage(BaseModel):
    role: str = Field(..., description="'user', 'assistant', or 'system'")
    content: str

class ChatRequest(BaseModel):
    resident_id: int
    unit_number: str
    community_id: int
    message: str
    conversation_history: Optional[List[ChatMessage]] = Field(default_factory=list)

class ActionExecutionResult(BaseModel):
    action_name: str
    status: str
    details: Dict[str, Any]

class ChatResponse(BaseModel):
    reply: str
    intent_detected: str
    confidence: float
    sources_referenced: List[str] = Field(default_factory=list)
    action_taken: Optional[ActionExecutionResult] = None
    timestamp: str
