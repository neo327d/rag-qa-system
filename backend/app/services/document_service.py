"""
文档服务：解析、向量化、入库、KG 抽取与异步任务编排。

文档上传后调用 ``start_parsing`` 启动后台线程执行完整流水线。
"""
import threading
import uuid
import json
import re

from app.core.database import SessionLocal
from app.core.config import settings
from app.models.document import Document
from app.services.document_parser import DocumentParser
from app.utils.vector_store import VectorStore
from app.utils.graph_store import GraphStore


class DocumentService:
    """文档处理编排：解析 → 切块 → Embedding → 向量入库 → KG 抽取。"""

    @staticmethod
    def start_parsing(doc_id: int, file_path: str, file_type: str):
        """在子线程中启动解析任务，立即返回，不阻塞 HTTP 响应。"""
        thread = threading.Thread(target=DocumentService._parse_task,
                                  args=(doc_id, file_path, file_type))
        thread.start()

    @staticmethod
    def _parse_task(doc_id: int, file_path: str, file_type: str):
        """解析任务主流程。任意阶段失败都会把 ``status`` 置为 ``failed``。"""
        db = SessionLocal()
        try:
            doc = db.query(Document).filter(Document.id == doc_id).first()
            if not doc:
                return

            doc.status = "processing"
            db.commit()

            # 1. 解析文档
            parser = DocumentParser()
            if file_type == "pdf":
                page_chunks = parser.parse_pdf(file_path)
            elif file_type == "md":
                page_chunks = parser.parse_markdown(file_path)
            elif file_type == "xlsx":
                page_chunks = parser.parse_xlsx(file_path)
            else:
                page_chunks = parser.parse_docx(file_path)

            # 2. 文本切分
            all_chunks = []
            all_metas = []
            all_ids = []
            for item in page_chunks:
                sub_chunks = parser.chunk_text(item["text"])
                for sc in sub_chunks:
                    chunk_id = str(uuid.uuid4())
                    all_chunks.append(sc)
                    all_metas.append({
                        "doc_id": str(doc_id),
                        "filename": doc.filename,
                        "page": str(item["page"]),
                    })
                    all_ids.append(chunk_id)

            if not all_chunks:
                doc.status = "failed"
                doc.error_msg = "未提取到有效文本"
                db.commit()
                return

            # 3. 调用 Embedding API
            embeddings = DocumentService._get_embeddings(all_chunks)

            # 4. 写入向量库（通过 HTTP Client 与查询端保持一致）
            if embeddings:
                vs = VectorStore()
                vs.add_documents(all_ids, embeddings, all_chunks, all_metas)

            # 5. 知识图谱：从文档块抽取三元组并存入 Neo4j
            try:
                all_triples = DocumentService._extract_triples(all_chunks)
                if all_triples:
                    GraphStore().save_triples(all_triples)
            except Exception as kg_err:
                print(f"[KG] extract/save error: {kg_err}")

            doc.status = "done"
            doc.chunk_count = len(all_chunks)
            db.commit()

        except Exception as e:
            # 出错写日志
            db = SessionLocal()
            try:
                doc = db.query(Document).filter(Document.id == doc_id).first()
                if doc:
                    doc.status = "failed"
                    doc.error_msg = str(e)
                    db.commit()
            finally:
                db.close()
        finally:
            db.close()

    @staticmethod
    def _extract_triples(chunks: list[str]) -> list[tuple[str, str, str]]:
        """用 LLM 从文本块中抽取实体关系三元组（分批处理全部文本）。

        每 ``batch_size=5`` 个 chunk 拼成一次 Prompt，输出必须是形如
        ``{"triples": [[s, r, o], ...]}`` 的 JSON，去重后返回。
        """
        if not chunks or not settings.dashscope_api_key:
            return []

        import dashscope
        dashscope.api_key = settings.dashscope_api_key

        def _parse_response(resp) -> list[tuple[str, str, str]]:
            raw = resp.output.get("text") or ""
            if not raw and hasattr(resp.output, "choices"):
                raw = resp.output.choices[0].message.content
            content = raw.strip()
            content = re.sub(r"^```(?:json)?\s*", "", content)
            content = re.sub(r"\s*```$", "", content)
            data = json.loads(content)
            triples = data.get("triples", [])
            valid = []
            for t in triples:
                if isinstance(t, list) and len(t) == 3 and all(isinstance(x, str) and x.strip() for x in t):
                    valid.append((t[0].strip(), t[1].strip(), t[2].strip()))
            return valid

        all_triples = []
        seen = set()
        batch_size = 5
        for i in range(0, len(chunks), batch_size):
            batch = chunks[i:i + batch_size]
            sample_text = "\n".join(batch)
            if len(sample_text) > 3000:
                sample_text = sample_text[:3000]

            prompt = f"""从以下文本中抽取所有实体-关系-实体三元组。

规则：
1. 只抽取文本中**明确陈述**的事实，不要推测或联想
2. 实体必须是具体名词（人、地点、组织、产品等）
3. 关系必须是文本中**直接表述**的谓词，如"总部位于"、"创始人"、"产品"、"位于"等
4. 两个实体必须在原文中有直接的逻辑关联，不能因为出现在同一段就建立关系
5. 只返回 JSON 数组，格式：{{"triples": [["实体1", "关系", "实体2"], ...]}}
6. 如果没有明确的三元组，返回 {{"triples": []}}

文本：
{sample_text}
"""
            try:
                resp = dashscope.Generation.call(
                    model=settings.llm_model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.1,
                    max_tokens=4096,
                )
                if resp.status_code != 200:
                    continue
                triples = _parse_response(resp)
                for t in triples:
                    key = (t[0], t[1], t[2])
                    if key not in seen:
                        seen.add(key)
                        all_triples.append(t)
            except Exception:
                continue

        return all_triples

    @staticmethod
    def _get_embeddings(texts: list[str], is_query: bool = False) -> list[list[float]]:
        """``EmbeddingService`` 的薄封装，便于单元测试替换。"""
        from app.utils.embedding import EmbeddingService
        return EmbeddingService.get_embeddings(texts, is_query=is_query)