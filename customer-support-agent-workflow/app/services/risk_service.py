from typing import List, Tuple

HIGH_RISK_KEYWORDS = {
    "强烈投诉": ["投诉", "非常不满", "太差", "欺骗", "骗子"],
    "威胁曝光、起诉、举报": ["曝光", "起诉", "律师", "举报", "监管", "消协", "媒体"],
    "个人隐私或数据泄露": ["隐私", "泄露", "个人信息", "数据泄露", "身份证"],
    "账号安全问题": ["盗号", "异常登录", "被盗", "密码被改", "账号安全"],
    "大额退款": ["大额", "5000", "一万", "10000", "十万"],
    "退款争议": ["退款争议", "不给退", "拒绝退款", "退款金额不对"],
    "法律责任": ["法律责任", "赔偿", "违约", "法院"],
    "监管投诉": ["监管投诉", "监管部门", "市场监管"],
    "用户情绪激烈": ["愤怒", "气死", "必须", "马上", "立刻", "无法接受"],
}

MEDIUM_RISK_TYPES = {"投诉建议", "隐私与安全问题", "法律与合规问题"}


def detect_risk(user_query: str, ticket_type: str, retrieved_context: str) -> Tuple[str, List[str], str]:
    reasons: List[str] = []
    for reason, keywords in HIGH_RISK_KEYWORDS.items():
        if any(keyword in user_query for keyword in keywords):
            reasons.append(reason)

    if not retrieved_context or retrieved_context == "no_relevant_context":
        reasons.append("知识库没有明确答案")

    if reasons:
        return "high", sorted(set(reasons)), "human_handoff"

    if ticket_type in MEDIUM_RISK_TYPES:
        return "medium", ["工单类型需要谨慎处理"], "auto_reply"

    return "low", [], "auto_reply"
