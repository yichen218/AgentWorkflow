from sqlalchemy import Column, DateTime, Integer, String, Text, func
from app.database.db import Base


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    user_query = Column(Text, nullable=False)
    intent = Column(String(100), default="")
    ticket_type = Column(String(50), default="其他问题")
    risk_level = Column(String(20), default="low")
    decision = Column(String(30), default="auto_reply")
    customer_reply = Column(Text, default="")
    ticket_summary = Column(Text, default="")
    suggested_next_action = Column(Text, default="")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
