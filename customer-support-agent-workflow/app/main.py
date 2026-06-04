from fastapi import FastAPI, HTTPException

from app.graph.workflow import run_ticket_workflow
from app.models.schemas import ChatRequest, ChatResponse
from app.services.ticket_service import TicketService

app = FastAPI(title="Customer Support Agent Workflow", version="1.0.0")
ticket_service = TicketService()


@app.get("/health")
def health() -> dict:
    return {"status": "ok", "service": "customer-support-agent-workflow"}


@app.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    try:
        state = run_ticket_workflow(request.user_query)
        ticket_service.save_ticket(state)
        return ChatResponse(**{k: state[k] for k in ChatResponse.model_fields.keys()})
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"workflow execution failed: {exc}") from exc


@app.get("/tickets")
def tickets() -> list[dict]:
    return ticket_service.list_tickets()
