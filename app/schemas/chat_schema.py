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


class HealthBiomarkerContextItem(BaseModel):
    biomarker_code: str
    biomarker_name: str
    numeric_value: float
    unit: str
    observed_date: str
    lab_name: Optional[str] = None
    reference_text: Optional[str] = None
    status_flag: Optional[str] = None


class HealthRecordContextItem(BaseModel):
    record_type: str
    title: str
    record_date: str
    notes: Optional[str] = None


class HealthMedicationContextItem(BaseModel):
    item_type: str = "MEDICATION"
    name: str
    dosage: Optional[str] = None
    frequency: Optional[str] = None
    start_date: Optional[str] = None


class HealthAssistRequest(BaseModel):
    resident_id: int
    patient_id: str
    patient_name: str
    ai_consent_acked: bool
    question: str
    biomarkers: List[HealthBiomarkerContextItem] = Field(default_factory=list)
    records: List[HealthRecordContextItem] = Field(default_factory=list)
    medications: List[HealthMedicationContextItem] = Field(default_factory=list)


class HealthSourceCitation(BaseModel):
    source_type: str
    title: str
    date: Optional[str] = None
    detail: Optional[str] = None


class HealthAssistResponse(BaseModel):
    reply: str
    sources: List[HealthSourceCitation] = Field(default_factory=list)
    missing_data_notes: Optional[str] = None
    safety_notice: str
    timestamp: str
