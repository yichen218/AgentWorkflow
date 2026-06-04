import re
from typing import Any, Dict

from app.graph.state import TicketState
from app.prompts.answer_prompt import ANSWER_PROMPT
from app.prompts.classify_prompt import CLASSIFY_PROMPT
from app.prompts.intent_prompt import INTENT_PROMPT
from app.prompts.risk_prompt import RISK_PROMPT
from app.prompts.summary_prompt import SUMMARY_PROMPT
from app.services.llm_service import LLMService
from app.services.retrieval_service import RetrievalService
from app.services.risk_service import detect_risk

TICKET_TYPES = [
    "账号问题", "支付问题", "退款问题", "订单问题", "产品使用问题", "技术故障", "投诉建议",
    "隐私与安全问题", "法律与合规问题", "其他问题",
]

_llm = LLMService()
_retrieval = RetrievalService()


def intent_recognition_node(state: TicketState) -> Dict[str, Any]:
    user_query = state.get("user_query", "")
    fallback = _fallback_intent(user_query)
    result = _llm.complete_json(INTENT_PROMPT.format(user_query=user_query), fallback)
    key_info = result.get("key_information") or fallback["key_information"]
    return {"intent": result.get("intent") or fallback["intent"], "key_information": key_info}


def ticket_classification_node(state: TicketState) -> Dict[str, Any]:
    user_query = state.get("user_query", "")
    intent = state.get("intent", "")
    fallback = _fallback_classification(user_query, intent)
    result = _llm.complete_json(CLASSIFY_PROMPT.format(user_query=user_query, intent=intent), fallback)
    ticket_type = result.get("ticket_type") if result.get("ticket_type") in TICKET_TYPES else fallback["ticket_type"]
    return {"ticket_type": ticket_type, "classification_reason": result.get("classification_reason", fallback["classification_reason"])}


def retrieval_node(state: TicketState) -> Dict[str, Any]:
    retrieval_query = _retrieval.build_retrieval_query(
        state.get("user_query", ""), state.get("intent", ""), state.get("ticket_type", "")
    )
    retrieved_context = _retrieval.retrieve(retrieval_query)
    return {"retrieval_query": retrieval_query, "retrieved_context": retrieved_context}


def risk_detection_node(state: TicketState) -> Dict[str, Any]:
    fallback_level, fallback_reasons, fallback_decision = detect_risk(
        state.get("user_query", ""), state.get("ticket_type", "其他问题"), state.get("retrieved_context", "")
    )
    fallback = {"risk_level": fallback_level, "risk_reasons": fallback_reasons, "decision": fallback_decision}
    result = _llm.complete_json(
        RISK_PROMPT.format(
            user_query=state.get("user_query", ""),
            ticket_type=state.get("ticket_type", ""),
            retrieved_context=state.get("retrieved_context", ""),
        ),
        fallback,
    )
    risk_level = result.get("risk_level") if result.get("risk_level") in {"low", "medium", "high"} else fallback_level
    decision = result.get("decision") if result.get("decision") in {"auto_reply", "human_handoff"} else fallback_decision
    if risk_level == "high":
        decision = "human_handoff"
    return {"risk_level": risk_level, "risk_reasons": result.get("risk_reasons") or fallback_reasons, "decision": decision}


def answer_generation_node(state: TicketState) -> Dict[str, Any]:
    context = state.get("retrieved_context", "")
    fallback_reply = _fallback_answer(state)
    if not context or context == "no_relevant_context":
        return {"customer_reply": fallback_reply}
    content = _llm.complete(
        ANSWER_PROMPT.format(
            user_query=state.get("user_query", ""),
            ticket_type=state.get("ticket_type", ""),
            retrieved_context=context,
        )
    )
    return {"customer_reply": (content or fallback_reply).strip()}


def human_handoff_node(state: TicketState) -> Dict[str, Any]:
    ticket_type = state.get("ticket_type", "其他问题")
    reasons = "、".join(state.get("risk_reasons", [])) or "需要进一步核验"
    reply = (
        f"您好，您的问题涉及{ticket_type}，当前情况包含{reasons}，为避免信息不准确，建议转接人工客服继续处理。"
        "请补充相关订单号、账号信息、支付流水或问题截图，我们会在核验后给出处理建议。"
    )
    return {"customer_reply": reply, "decision": "human_handoff"}


def ticket_summary_node(state: TicketState) -> Dict[str, Any]:
    fallback = _fallback_summary(state)
    result = _llm.complete_json(
        SUMMARY_PROMPT.format(
            user_query=state.get("user_query", ""),
            intent=state.get("intent", ""),
            ticket_type=state.get("ticket_type", ""),
            risk_level=state.get("risk_level", ""),
            risk_reasons=state.get("risk_reasons", []),
            decision=state.get("decision", ""),
            customer_reply=state.get("customer_reply", ""),
        ),
        fallback,
    )
    return {
        "ticket_summary": result.get("ticket_summary") or fallback["ticket_summary"],
        "suggested_next_action": result.get("suggested_next_action") or fallback["suggested_next_action"],
    }


def route_after_risk(state: TicketState) -> str:
    if state.get("risk_level") == "high" or state.get("decision") == "human_handoff":
        return "human_handoff"
    return "auto_reply"


def _fallback_intent(user_query: str) -> Dict[str, Any]:
    emotion = "激烈" if any(k in user_query for k in ["愤怒", "气死", "投诉", "起诉", "举报", "曝光"]) else "平和"
    order_match = re.search(r"(?:订单号|订单|order)[：: ]*([A-Za-z0-9_-]+)", user_query, flags=re.IGNORECASE)
    intent = "其他咨询"
    for keyword, value in [
        ("退款", "退款咨询"), ("支付", "支付问题处理"), ("发票", "发票申请"), ("账号", "账号服务"),
        ("手机号", "账号资料修改"), ("故障", "技术故障排查"), ("投诉", "投诉处理"), ("隐私", "隐私安全处理"),
    ]:
        if keyword in user_query:
            intent = value
            break
    return {
        "intent": intent,
        "key_information": {
            "user_issue": user_query,
            "mentioned_product": "产品" if "产品" in user_query else "",
            "mentioned_order_id": order_match.group(1) if order_match else "",
            "mentioned_time": _extract_time(user_query),
            "user_emotion": emotion,
        },
    }


def _fallback_classification(user_query: str, intent: str) -> Dict[str, str]:
    text = user_query + intent
    mapping = [
        (["退款", "退钱", "到账"], "退款问题"),
        (["支付", "扣款", "付款", "发票"], "支付问题"),
        (["订单", "物流", "发货"], "订单问题"),
        (["账号", "登录", "手机号", "验证码", "密码"], "账号问题"),
        (["故障", "报错", "打不开", "卡顿", "无响应"], "技术故障"),
        (["投诉", "建议", "差评"], "投诉建议"),
        (["隐私", "泄露", "盗号", "安全"], "隐私与安全问题"),
        (["起诉", "律师", "监管", "法律", "合规"], "法律与合规问题"),
        (["产品", "使用", "功能", "怎么"], "产品使用问题"),
    ]
    for keywords, ticket_type in mapping:
        if any(keyword in text for keyword in keywords):
            return {"ticket_type": ticket_type, "classification_reason": f"命中关键词：{ticket_type}"}
    return {"ticket_type": "其他问题", "classification_reason": "未命中明确分类关键词"}


def _fallback_answer(state: TicketState) -> str:
    ticket_type = state.get("ticket_type", "其他问题")
    context = state.get("retrieved_context", "")
    if not context or context == "no_relevant_context":
        return "您好，目前知识库中没有找到足够明确的信息。请补充订单号、账号、发生时间或问题截图，我会协助进一步核实。"
    if ticket_type == "退款问题":
        return "您好，退款审核通过后通常会原路退回，到账时间一般为 3-7 个工作日，具体以支付渠道处理为准。如存在争议或大额退款，请补充订单号由人工核验。"
    if ticket_type == "支付问题":
        return "您好，支付失败可先检查网络、余额、银行卡限额和订单是否超时，也可以更换支付方式重试。如出现重复扣款，请提供支付流水号和截图。"
    if ticket_type == "账号问题":
        return "您好，账号相关问题可优先通过绑定手机号、邮箱验证码或实名信息验证处理。若无法完成验证，请补充账号、注册手机号和问题截图。"
    return "您好，根据知识库信息，建议您先按帮助中心对应步骤排查；如果仍无法解决，请补充具体场景、发生时间和截图，便于继续核实。"


def _fallback_summary(state: TicketState) -> Dict[str, str]:
    summary = (
        f"用户问题：{state.get('user_query', '')}\n"
        f"识别意图：{state.get('intent', '')}\n"
        f"工单类型：{state.get('ticket_type', '')}\n"
        f"风险等级：{state.get('risk_level', '')}\n"
        f"处理决策：{state.get('decision', '')}\n"
        f"风险原因：{'、'.join(state.get('risk_reasons', [])) or '无'}"
    )
    next_action = "转人工客服核验并跟进" if state.get("decision") == "human_handoff" else "自动回复后观察用户是否补充信息或继续追问"
    return {"ticket_summary": summary, "suggested_next_action": next_action}


def _extract_time(text: str) -> str:
    for keyword in ["今天", "昨天", "上周", "本周", "刚刚", "三天前", "一周前"]:
        if keyword in text:
            return keyword
    return ""
