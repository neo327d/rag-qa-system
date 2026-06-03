"""
Chroma 向量库访问层。

使用 HTTP 客户端连接独立部署的 ChromaDB，集合名固定为 ``rag_docs``，
距离度量使用余弦相似度。
"""
import chromadb
from chromadb.config import Settings
from app.core.config import settings


class VectorStore:
    """Chroma 集合的轻量包装。"""

    def __init__(self):
        # 1. 初始化 Chroma 客户端
        self.client = chromadb.HttpClient(
            host=settings.chroma_host,
            port=settings.chroma_port,
            settings=Settings(
                allow_reset=True,
                anonymized_telemetry=False
            )
        )
        # 2. 创建/获取集合
        self.collection = self.client.get_or_create_collection(
            name="rag_docs",
            metadata={"hnsw:space": "cosine"}
        )
        print("Chroma connected, collection ready")

    def add_documents(self, ids: list[str], embeddings: list[list[float]],
                      documents: list[str], metadatas: list[dict]):
        """写入向量与元数据；写入前对 ``None``/容器类型做清洗。"""
        # 清洗 metadata，避免 list/dict 报错
        for m in metadatas:
            for k, v in list(m.items()):
                if v is None:
                    m[k] = "null"
                elif isinstance(v, (list, dict)):
                    m[k] = str(v)
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )

    def search(self, query_embedding: list[float], top_k: int = 5):
        """按向量相似度检索，返回 Chroma 原生 ``query`` 结果。"""
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=top_k,
        )
        return results

    def delete_by_metadata(self, field: str, value: str):
        """按元数据字段精确删除向量（用于重建/清理）。"""
        self.collection.delete(where={field: value})

    def count(self) -> int:
        """返回集合内向量总数。"""
        return self.collection.count()