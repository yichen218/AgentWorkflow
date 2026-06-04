INTENT_PROMPT = """
你是企业客服工单系统的意图识别节点。请从用户问题中识别意图并抽取关键信息。
只返回 JSON，格式：
{{
  "intent": "",
  "key_information": {{
    "user_issue": "",
    "mentioned_product": "",
    "mentioned_order_id": "",
    "mentioned_time": "",
    "user_emotion": ""
  }}
}}
用户问题：{user_query}
"""
