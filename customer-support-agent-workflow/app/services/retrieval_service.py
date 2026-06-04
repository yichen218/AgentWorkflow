from __future__ import annotations

import re
from dataclasses import dataclass
from pathlib import Path
from typing import List, Tuple

from app.config import DATA_DIR
from app.services.default_knowledge_base import DEFAULT_KB


@dataclass
class DocumentChunk:
    source: str
    text: str
    score: float = 0.0


class RetrievalService:
    """Local markdown knowledge base retrieval with optional Chroma vector search and lexical fallback."""

    def __init__(self, data_dir: Path = DATA_DIR) -> None:
        self.data_dir = data_dir
        self.ensure_knowledge_base()

    def ensure_knowledge_base(self) -> None:
        self.data_dir.mkdir(parents=True, exist_ok=True)
        for filename, content in DEFAULT_KB.items():
            path = self.data_dir / filename
            if not path.exists():
                path.write_text(content, encoding="utf-8")

    def build_retrieval_query(self, user_query: str, intent: str, ticket_type: str) -> str:
        return " ".join(part for part in [user_query, intent, ticket_type] if part).strip()

    def retrieve(self, query: str, top_k: int = 3) -> str:
        docs = self._load_chunks()
        if not docs:
            return "no_relevant_context"

        # Lexical search is deterministic, dependency-light, and works well for the demo FAQ corpus.
        scored = [(self._score(query, chunk.text), chunk) for chunk in docs]
        selected = [chunk for score, chunk in sorted(scored, key=lambda item: item[0], reverse=True) if score > 0][:top_k]
        if not selected:
            return "no_relevant_context"
        return "\n\n".join(f"[{chunk.source}]\n{chunk.text}" for chunk in selected)

    def _load_chunks(self) -> List[DocumentChunk]:
        chunks: List[DocumentChunk] = []
        for path in sorted(self.data_dir.glob("*.md")):
            text = path.read_text(encoding="utf-8")
            sections = [s.strip() for s in re.split(r"\n(?=## )", text) if s.strip()]
            for section in sections:
                chunks.append(DocumentChunk(source=path.name, text=section))
        return chunks

    @staticmethod
    def _score(query: str, text: str) -> float:
        query_terms = set(re.findall(r"[\w\u4e00-\u9fff]+", query.lower()))
        if not query_terms:
            return 0.0
        text_lower = text.lower()
        score = 0.0
        for term in query_terms:
            if term in text_lower:
                score += 2.0 if len(term) > 1 else 0.5
        keyword_boosts: List[Tuple[str, str]] = [
            ("退款", "退款"), ("到账", "到账"), ("账号", "账号"), ("手机号", "手机号"),
            ("支付", "支付"), ("发票", "发票"), ("故障", "故障"), ("产品", "产品"),
            ("隐私", "隐私"), ("安全", "安全"), ("订单", "订单"), ("物流", "物流"),
            ("投诉", "投诉"), ("赔偿", "赔偿"), ("合同", "合同"), ("权限", "权限"),
            ("企业", "企业"), ("对公", "对公"), ("转账", "转账"), ("核销", "核销"),
            ("流水", "流水"), ("重复扣款", "重复扣款"), ("发货", "发货"), ("签收", "签收"),
        ]
        for q_kw, t_kw in keyword_boosts:
            if q_kw in query and t_kw in text:
                score += 3.0
        return score
