from app.graph.workflow import run_ticket_workflow


REQUIRED_FIELDS = {
    "user_query",
    "intent",
    "ticket_type",
    "key_information",
    "retrieval_query",
    "retrieved_context",
    "risk_level",
    "risk_reasons",
    "decision",
    "customer_reply",
    "ticket_summary",
    "suggested_next_action",
}


def test_product_question_can_auto_reply():
    result = run_ticket_workflow("产品如何修改绑定手机号？")

    assert result["decision"] == "auto_reply"
    assert result["risk_level"] in {"low", "medium"}
    assert result["customer_reply"]


def test_workflow_returns_complete_fields():
    result = run_ticket_workflow("支付失败怎么办？")

    assert REQUIRED_FIELDS.issubset(result.keys())
    for field in REQUIRED_FIELDS:
        assert field in result
