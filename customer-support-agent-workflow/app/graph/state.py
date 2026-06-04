from typing import Any, Dict, List, TypedDict


class TicketState(TypedDict, total=False):
    user_query: str
    intent: str
    ticket_type: str
    classification_reason: str
    key_information: Dict[str, Any]
    retrieval_query: str
    retrieved_context: str
    risk_level: str
    risk_reasons: List[str]
    decision: str
    customer_reply: str
    ticket_summary: str
    suggested_next_action: str
