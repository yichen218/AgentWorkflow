CLASSIFY_PROMPT = """
你是客服工单分类节点。请根据用户问题和意图，将工单分类到以下类型之一：
账号问题、支付问题、退款问题、订单问题、产品使用问题、技术故障、投诉建议、隐私与安全问题、法律与合规问题、其他问题。
只返回 JSON：{{"ticket_type":"", "classification_reason":""}}
用户问题：{user_query}
意图：{intent}
"""
