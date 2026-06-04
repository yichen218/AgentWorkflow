from typing import Dict

from app.graph.nodes import (
    answer_generation_node,
    human_handoff_node,
    intent_recognition_node,
    retrieval_node,
    risk_detection_node,
    route_after_risk,
    ticket_classification_node,
    ticket_summary_node,
)
from app.graph.state import TicketState

try:
    from langgraph.graph import END, START, StateGraph
except Exception:  # pragma: no cover - only used when dependency is absent
    END = "__end__"
    START = "__start__"
    StateGraph = None


def build_workflow():
    """Build the LangGraph stateful workflow with a conditional risk decision edge."""
    if StateGraph is None:
        return None

    graph = StateGraph(TicketState)
    graph.add_node("intent_recognition_node", intent_recognition_node)
    graph.add_node("ticket_classification_node", ticket_classification_node)
    graph.add_node("retrieval_node", retrieval_node)
    graph.add_node("risk_detection_node", risk_detection_node)
    graph.add_node("answer_generation_node", answer_generation_node)
    graph.add_node("human_handoff_node", human_handoff_node)
    graph.add_node("ticket_summary_node", ticket_summary_node)

    graph.add_edge(START, "intent_recognition_node")
    graph.add_edge("intent_recognition_node", "ticket_classification_node")
    graph.add_edge("ticket_classification_node", "retrieval_node")
    graph.add_edge("retrieval_node", "risk_detection_node")
    graph.add_conditional_edges(
        "risk_detection_node",
        route_after_risk,
        {"human_handoff": "human_handoff_node", "auto_reply": "answer_generation_node"},
    )
    graph.add_edge("human_handoff_node", "ticket_summary_node")
    graph.add_edge("answer_generation_node", "ticket_summary_node")
    graph.add_edge("ticket_summary_node", END)
    return graph.compile()


_app = build_workflow()


def run_ticket_workflow(user_query: str) -> Dict:
    initial_state: TicketState = {
        "user_query": user_query,
        "intent": "",
        "ticket_type": "",
        "key_information": {},
        "retrieval_query": "",
        "retrieved_context": "",
        "risk_level": "low",
        "risk_reasons": [],
        "decision": "auto_reply",
        "customer_reply": "",
        "ticket_summary": "",
        "suggested_next_action": "",
    }
    if _app is not None:
        result = _app.invoke(initial_state)
    else:
        result = _run_without_langgraph(initial_state)
    return _ensure_complete_fields(result)


def _run_without_langgraph(state: TicketState) -> Dict:
    state.update(intent_recognition_node(state))
    state.update(ticket_classification_node(state))
    state.update(retrieval_node(state))
    state.update(risk_detection_node(state))
    if route_after_risk(state) == "human_handoff":
        state.update(human_handoff_node(state))
    else:
        state.update(answer_generation_node(state))
    state.update(ticket_summary_node(state))
    return dict(state)


def _ensure_complete_fields(result: Dict) -> Dict:
    defaults = {
        "user_query": "",
        "intent": "",
        "ticket_type": "其他问题",
        "key_information": {},
        "retrieval_query": "",
        "retrieved_context": "",
        "risk_level": "low",
        "risk_reasons": [],
        "decision": "auto_reply",
        "customer_reply": "",
        "ticket_summary": "",
        "suggested_next_action": "",
    }
    defaults.update(result)
    return defaults
