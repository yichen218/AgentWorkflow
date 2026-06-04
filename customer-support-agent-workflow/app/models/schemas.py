from typing import Any, Dict, List, Literal, Optional
from pydantic import BaseModel, Field


class ChatRequest(BaseModel):
    user_query: str = Field(..., min_length=1, description="用户输入问题")


class ChatResponse(BaseModel):
    intent: str
    ticket_type: str
    key_information: Dict[str, Any]
    risk_level: Literal["low", "medium", "high"]
    risk_reasons: List[str]
    decision: Literal["auto_reply", "human_handoff"]
    customer_reply: str
    ticket_summary: str
    suggested_next_action: str


class TicketRecord(BaseModel):
    id: int
    user_query: str
    intent: str
    ticket_type: str
    risk_level: str
    decision: str
    customer_reply: str
    ticket_summary: str
    suggested_next_action: str
    created_at: str


class IntentResult(BaseModel):
    intent: str = "其他咨询"
    key_information: Dict[str, Any] = Field(default_factory=dict)


class ClassificationResult(BaseModel):
    ticket_type: str = "其他问题"
    classification_reason: str = "fallback"


class RiskResult(BaseModel):
    risk_level: Literal["low", "medium", "high"] = "low"
    risk_reasons: List[str] = Field(default_factory=list)
    decision: Literal["auto_reply", "human_handoff"] = "auto_reply"


class SummaryResult(BaseModel):
    ticket_summary: str
    suggested_next_action: str
