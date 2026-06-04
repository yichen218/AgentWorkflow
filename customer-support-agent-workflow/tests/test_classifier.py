from app.graph.nodes import ticket_classification_node


def test_refund_query_classified_as_refund():
    state = {
        "user_query": "我上周申请退款了，到现在还没到账，订单号是 ORD123",
        "intent": "查询退款进度",
        "key_information": {},
    }

    result = ticket_classification_node(state)

    assert result["ticket_type"] == "退款问题"
