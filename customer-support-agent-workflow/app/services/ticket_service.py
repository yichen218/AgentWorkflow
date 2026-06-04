from typing import Dict, List
from sqlalchemy.orm import Session

from app.database.db import SessionLocal, init_db
from app.database.models import Ticket


class TicketService:
    """Persistence boundary for ticket records."""

    def __init__(self) -> None:
        init_db()

    def save_ticket(self, state: Dict) -> Ticket:
        with SessionLocal() as db:
            ticket = Ticket(
                user_query=state.get("user_query", ""),
                intent=state.get("intent", ""),
                ticket_type=state.get("ticket_type", "其他问题"),
                risk_level=state.get("risk_level", "low"),
                decision=state.get("decision", "auto_reply"),
                customer_reply=state.get("customer_reply", ""),
                ticket_summary=state.get("ticket_summary", ""),
                suggested_next_action=state.get("suggested_next_action", ""),
            )
            db.add(ticket)
            db.commit()
            db.refresh(ticket)
            return ticket

    def list_tickets(self, limit: int = 100) -> List[Dict]:
        with SessionLocal() as db:
            rows = db.query(Ticket).order_by(Ticket.id.desc()).limit(limit).all()
            return [self._to_dict(row) for row in rows]

    @staticmethod
    def _to_dict(ticket: Ticket) -> Dict:
        return {
            "id": ticket.id,
            "user_query": ticket.user_query,
            "intent": ticket.intent,
            "ticket_type": ticket.ticket_type,
            "risk_level": ticket.risk_level,
            "decision": ticket.decision,
            "customer_reply": ticket.customer_reply,
            "ticket_summary": ticket.ticket_summary,
            "suggested_next_action": ticket.suggested_next_action,
            "created_at": ticket.created_at.isoformat() if ticket.created_at else "",
        }
