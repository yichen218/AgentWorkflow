from app.graph.nodes import risk_detection_node


def test_legal_threat_is_high_risk():
    state = {
        "user_query": "你们泄露了我的个人信息，我要起诉并向监管部门举报",
        "ticket_type": "隐私与安全问题",
        "retrieved_context": "账号安全与隐私问题需要人工核验。",
    }

    result = risk_detection_node(state)

    assert result["risk_level"] == "high"
    assert result["decision"] == "human_handoff"
    assert result["risk_reasons"]
