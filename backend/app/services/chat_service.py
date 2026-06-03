"""
智能问答业务服务。

串联：向量检索 → 关键词兜底 → 知识图谱增强 → LLM 生成 → 历史入库。
"""
import json
import time
import logging
import re
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.core.config import settings
from app.models.chat import ChatHistory
from app.models.document import Document
from app.utils.vector_store import VectorStore
from app.services.document_service import DocumentService
from app.utils.graph_store import GraphStore

logger = logging.getLogger(__name__)


class ChatService:
    """问答主流程：检索 + KG 增强 + LLM 生成。"""

    @staticmethod
    def _extract_keywords(text: str) -> list[str]:
        """基于标点/空白切分并去重，最多返回 5 个长度 ≥ 2 的关键词。"""
        keywords = []
        parts = re.split(r'[？?，,\s。\n\r！!；;：:：]', text)
        for p in parts:
            p = p.strip().strip('.')
            if len(p) >= 2 and p not in keywords:
                keywords.append(p)
        if not keywords:
            keywords = [text[:20]]
        return keywords[:5]

    @staticmethod
    def _search_kg(question: str) -> str:
        """根据问题在 Neo4j 中查找相关三元组，格式化为 Prompt 段落。"""
        try:
            kg = GraphStore()
            all_triples = []
            seen = set()
            keywords = ChatService._extract_keywords(question)
            keywords.append(question[:50])
            for kw in keywords:
                try:
                    results = kg.search_related(kw, limit=15)
                    for r in results:
                        key = (r["subject"], r["relation"], r["object"])
                        if key not in seen:
                            seen.add(key)
                            all_triples.append(r)
                except Exception:
                    continue
                if len(all_triples) >= 30:
                    break
            if not all_triples:
                return ""
            lines = []
            for r in all_triples[:30]:
                lines.append(f"  - {r['subject']} → [{r['relation']}] → {r['object']}")
            return "知识图谱实体关系：\n" + "\n".join(lines)
        except Exception as e:
            logger.warning(f"KG search failed: {e}")
            return ""

    @staticmethod
    def _keyword_search(db: Session, question: str, top_k: int = 5) -> list[dict]:
        """向量检索无结果时的兜底：在文档名中做模糊匹配。"""
        keywords = ChatService._extract_keywords(question)
        if not keywords:
            return []
        conditions = []
        for kw in keywords:
            kw_cond = or_()
            for part in re.split(r'[\s]', kw):
                if len(part) >= 2:
                    kw_cond = kw_cond | Document.filename.like(f"%{part}%")
            if kw_cond is not None:
                conditions.append(kw_cond)
        if not conditions:
            return []
        query = db.query(Document).filter(
            Document.is_deleted == 0,
            Document.status == "done",
            or_(*conditions),
        ).limit(top_k).all()
        return [{"doc_id": str(d.id), "filename": d.filename, "page": "1"} for d in query]

    @staticmethod
    def answer_question(db: Session, user_id: int, question: str) -> dict:
        """RAG 主入口：检索 → 拼 Prompt → 调 LLM → 写历史。

        Args:
            db: 数据库 Session。
            user_id: 提问用户 ID。
            question: 原始问题文本。

        Returns:
            含 ``id``、``answer``、``sources``、``duration_ms`` 的字典。
        """
        start_time = time.time()

        vs = VectorStore()
        query_embedding = DocumentService._get_embeddings([question], is_query=True)[0]
        search_results = vs.search(query_embedding, top_k=5)

        context_parts = [doc for doc in search_results["documents"][0]]
        vector_has_content = any(p.strip() for p in context_parts)

        context = ""
        sources = []

        if vector_has_content:
            context = "\n".join(context_parts)
            for meta in search_results["metadatas"][0]:
                sources.append({
                    "doc_id": meta.get("doc_id"),
                    "filename": meta.get("filename"),
                    "page": meta.get("page")
                })
        else:
            kw_sources = ChatService._keyword_search(db, question)
            if kw_sources:
                doc_ids = [int(s["doc_id"]) for s in kw_sources]
                docs = db.query(Document).filter(Document.id.in_(doc_ids)).all()
                sources = kw_sources
                for d in docs:
                    context += f"[{d.filename}] 文件名匹配到关键词，内容详见原文档。\n"

        kg_context = ChatService._search_kg(question)

        prompt = f"""基于以下知识库内容和知识图谱关系回答问题。要求：
1. 优先使用知识库中的信息进行回答
2. 如果问题涉及知识图谱中的实体关系，在回答中引用相关关系
3. 仅使用提供的信息，不要编造
4. 回答风格参考政府财政问答回复，专业、准确、引用具体文件名或文号

知识库内容：
{context}

{kg_context}

用户问题：{question}
"""
        answer = ChatService._call_llm(prompt)

        duration = int((time.time() - start_time) * 1000)

        history = ChatHistory(
            user_id=user_id,
            question=question,
            answer=answer,
            sources=sources,
            duration_ms=duration,
        )
        db.add(history)
        db.commit()
        db.refresh(history)

        return {
            "id": history.id,
            "answer": answer,
            "sources": sources,
            "duration_ms": duration,
        }

    @staticmethod
    def _call_llm(prompt: str) -> str:
        """调用 DashScope 兼容的 LLM（OpenAI 兼容接口的 generation.call）。"""
        try:
            import dashscope
            dashscope.api_key = settings.dashscope_api_key

            resp = dashscope.Generation.call(
                model=settings.llm_model,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.7,
                max_tokens=2048,
                result_format="message",
            )

            if resp.status_code == 200:
                if hasattr(resp.output, "choices") and resp.output.choices:
                    text = resp.output.choices[0].message.content or ""
                    return text.strip()
                return resp.output.get("text", "").strip()

            return f"API错误：{resp}"

        except Exception as e:
            logger.error(f"大模型调用失败: {str(e)}")
            return f"我现在有点忙，请稍后再试~（错误：{str(e)[:50]}）"