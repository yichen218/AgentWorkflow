import os
import requests
import streamlit as st

API_BASE_URL = os.getenv("API_BASE_URL", "http://127.0.0.1:8000")

st.set_page_config(page_title="客服工单 Agent Workflow", layout="centered")
st.title("基于 LangGraph 的企业客服工单 Agent Workflow")
st.caption("展示意图识别、分类、检索、风险检测、条件路由、自动回复/人工转接和摘要生成。")

user_query = st.text_area("请输入用户问题", height=140, placeholder="例如：我申请退款三天了还没到账，订单号 ORD123")

if st.button("提交工单", type="primary"):
    if not user_query.strip():
        st.warning("请输入用户问题。")
    else:
        try:
            response = requests.post(f"{API_BASE_URL}/chat", json={"user_query": user_query}, timeout=60)
            response.raise_for_status()
            data = response.json()
            col1, col2, col3 = st.columns(3)
            col1.metric("工单类型", data.get("ticket_type", ""))
            col2.metric("风险等级", data.get("risk_level", ""))
            col3.metric("处理决策", data.get("decision", ""))

            st.subheader("客服回复")
            st.write(data.get("customer_reply", ""))
            st.subheader("工单摘要")
            st.text(data.get("ticket_summary", ""))
            st.subheader("下一步建议")
            st.info(data.get("suggested_next_action", ""))
        except Exception as exc:
            st.error(f"请求失败：{exc}")

