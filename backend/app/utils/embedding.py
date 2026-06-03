"""
文本向量化服务。

基于 ``sentence-transformers`` 的 BGE 中文模型，单例懒加载；
查询场景会自动添加 BGE 推荐的检索前缀以提升召回。
"""
import os as _os

# 兼容国内网络：未显式设置 HF 镜像时回退到 hf-mirror.com
_o = _os.environ.get("HF_ENDPOINT")
if not _o:
    _o = _os.environ.get("HF_MIRROR")
if not _o:
    _os.environ.setdefault("HF_ENDPOINT", "https://hf-mirror.com")


class EmbeddingService:
    """Embedding 单例：避免重复加载占用内存。"""

    _model = None

    @classmethod
    def _get_model(cls):
        """懒加载 BGE 中文模型（CPU 推理）。"""
        if cls._model is None:
            from sentence_transformers import SentenceTransformer
            cls._model = SentenceTransformer("BAAI/bge-small-zh-v1.5", device="cpu")
        return cls._model

    @classmethod
    def get_embeddings(cls, texts: list[str], is_query: bool = False) -> list[list[float]]:
        """对文本列表计算归一化向量。

        Args:
            texts: 待编码文本。
            is_query: 是否为查询端，True 时拼接 BGE 推荐前缀。

        Returns:
            ``list[list[float]]``，每个元素为一条向量。
        """
        if not texts:
            return []
        model = cls._get_model()
        if is_query:
            texts = [f"为这个句子生成表示以用于检索相关文章：{t}" for t in texts]
        embeddings = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
        return embeddings.tolist()
