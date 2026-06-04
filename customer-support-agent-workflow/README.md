# 基于 LangGraph 的企业客服工单 Agent Workflow 系统

## 1. 项目介绍

这是一个面向企业客服场景的工单处理 Agent Workflow 项目。系统不是普通聊天机器人，而是把客服问题处理拆成多个可控节点：意图识别、工单分类、知识库检索、风险检测、条件决策、自动回复、人工转接和工单摘要。

项目默认支持无 LLM Key 本地运行：当未配置 OpenAI-compatible API 或模型 JSON 解析失败时，系统会使用规则 fallback，便于演示、测试和面试复现。配置 API Key 后，节点会优先调用 LLM 生成结构化结果。

## 2. 系统架构

- `FastAPI`：提供 `/chat`、`/tickets`、`/health` 后端接口。
- `LangGraph`：使用 `StateGraph` 编排 stateful workflow 和 conditional edges。
- `LLMService`：封装 OpenAI-compatible Chat Completions，并提供 JSON 解析和 fallback。
- `RetrievalService`：自动初始化 `data/` 下 markdown 知识库，并进行本地相似度检索。
- `RiskService`：根据风险规则输出风险等级、原因和处理决策。
- `TicketService`：使用 SQLite 保存历史工单。
- `Streamlit`：提供简单前端页面。
- `pytest`：覆盖分类、风险、自动回复路径和完整字段返回。

## 3. Workflow 流程图

```mermaid
flowchart TD
    Start([Start]) --> A[intent_recognition_node]
    A --> B[ticket_classification_node]
    B --> C[retrieval_node]
    C --> D[risk_detection_node]
    D --> E{risk_level == high 或 decision == human_handoff?}
    E -- 是 --> F[human_handoff_node]
    E -- 否 --> G[answer_generation_node]
    F --> H[ticket_summary_node]
    G --> H
    H --> End([End])
```

## 4. 技术栈

- Python 3.10+
- LangGraph
- LangChain
- OpenAI-compatible LLM API
- FastAPI
- Streamlit
- Chroma / sentence-transformers 依赖预留
- Pydantic
- SQLite + SQLAlchemy
- pytest

## 5. 安装依赖

```bash
cd customer-support-agent-workflow
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate
pip install -r requirements.txt
```

如果你已经在上级目录有虚拟环境，也可以直接使用该环境安装依赖。

## 6. 配置 .env

复制 `.env.example` 为 `.env`：

```bash
cp .env.example .env
```

填写 OpenAI-compatible 配置：

```env
OPENAI_API_KEY=your_api_key
OPENAI_BASE_URL=https://api.openai.com/v1
OPENAI_MODEL=gpt-4o-mini
EMBEDDING_MODEL=sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2
```

不填写 `OPENAI_API_KEY` 也可以运行，系统会使用规则 fallback。

## 7. 启动 FastAPI

```bash
uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

健康检查：

```bash
curl http://127.0.0.1:8000/health
```

## 8. 启动 Streamlit

另开一个终端：

```bash
streamlit run frontend/streamlit_app.py
```

默认请求 `http://127.0.0.1:8000`，也可以通过环境变量覆盖：

```bash
set API_BASE_URL=http://127.0.0.1:8000
```

## 9. API 调用示例

### POST /chat

请求：

```bash
curl -X POST http://127.0.0.1:8000/chat \
  -H "Content-Type: application/json" \
  -d "{\"user_query\":\"我申请退款三天了还没到账，订单号 ORD123\"}"
```

响应字段：

```json
{
  "intent": "退款咨询",
  "ticket_type": "退款问题",
  "key_information": {},
  "risk_level": "low",
  "risk_reasons": [],
  "decision": "auto_reply",
  "customer_reply": "...",
  "ticket_summary": "...",
  "suggested_next_action": "..."
}
```

### GET /tickets

```bash
curl http://127.0.0.1:8000/tickets
```

### GET /health

```bash
curl http://127.0.0.1:8000/health
```

## 10. 项目亮点

- 使用 LangGraph `StateGraph` 显式建模客服工单流程，而不是单轮聊天。
- 通过 conditional edges 实现高风险问题自动转人工。
- 每个节点职责单一，便于观测、测试和替换。
- LLM 输出使用 JSON 解析，解析失败自动 fallback。
- 回答生成强约束：必须基于知识库，不编造政策，不承诺退款、赔偿、解封或恢复服务。
- 本地知识库和 SQLite 自动初始化，降低演示成本。
- 支持 OpenAI-compatible API，可切换不同模型服务。

## 11. 简历写法

项目：基于 LangGraph 的企业客服工单 Agent Workflow 系统

- 基于 LangGraph `StateGraph` 设计客服工单处理工作流，将用户问题拆分为意图识别、分类、检索、风险检测、条件路由、自动回复、人工转接和摘要生成等节点。
- 接入 OpenAI-compatible LLM API，并通过 Pydantic 和 JSON fallback 提升结构化输出稳定性。
- 构建本地 markdown 知识库检索服务，为客服回复提供可追溯上下文，避免模型编造业务政策。
- 设计高风险规则引擎，识别法律威胁、隐私泄露、账号安全、大额退款、强烈投诉等场景，并自动转人工处理。
- 使用 FastAPI、Streamlit、SQLite 和 pytest 完成端到端可运行 Demo，覆盖分类、风险判断和 workflow 完整字段测试。

## 12. 面试讲解思路

1. 先说明为什么不是普通 Chatbot：客服工单需要可控流程、风险分流、记录留痕和人工介入。
2. 讲 LangGraph 的价值：状态共享、节点编排、条件边、后续可扩展 persistence 和 human-in-the-loop。
3. 讲状态设计：`TicketState` 是节点之间的契约，每个节点只读写自己负责的字段。
4. 讲风险检测：高风险场景不能让模型自由回答，必须强制转人工。
5. 讲 RAG 约束：自动回复必须基于知识库，不允许编造政策或承诺结果。
6. 讲工程化：FastAPI 提供服务化接口，SQLite 记录工单，Streamlit 做演示界面，pytest 保证核心路径可回归。
7. 讲可扩展点：可替换向量库、接入真实工单系统、加入 LangGraph checkpoint、加入人工审批 UI 和流式执行。

## 运行测试

```bash
pytest -q
```
