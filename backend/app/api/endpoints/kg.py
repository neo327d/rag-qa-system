"""
知识图谱管理路由：实体/关系统计、可视化、搜索、详情、重建、增删三元组。

图谱由 ``GraphStore``（Neo4j）承载，所有接口仅管理员可访问。
"""
from fastapi import APIRouter, Depends, Query
import chromadb
from sqlalchemy.orm import Session
from app.utils.graph_store import GraphStore
from app.utils.auth import require_admin
from app.models.user import User
from app.core.database import get_db
from app.core.config import settings
from app.models.document import Document
from app.services.document_service import DocumentService
from pydantic import BaseModel

router = APIRouter(prefix="/kg", tags=["知识图谱"])


@router.get("/stats")
def get_kg_stats(_: User = Depends(require_admin)):
    """返回知识图谱的实体/关系数量。"""
    gs = GraphStore()
    return gs.get_stats()


@router.get("/graph")
def get_kg_graph(
    limit: int = Query(80, ge=1, le=2000),
    _: User = Depends(require_admin),
):
    """将三元组构造成可视化所需的节点与边列表。"""
    gs = GraphStore()
    triples = gs.get_all_triples(limit)
    nodes = {}
    edges = []
    node_id = 0
    edge_id = 0
    for t in triples:
        for name in (t["subject"], t["object"]):
            if name not in nodes:
                nodes[name] = {"id": node_id, "name": name, "symbolSize": 30}
                node_id += 1
        edges.append({
            "id": edge_id,
            "source": nodes[t["subject"]]["id"],
            "target": nodes[t["object"]]["id"],
            "sourceName": t["subject"],
            "targetName": t["object"],
            "label": t["relation"],
        })
        edge_id += 1
    return {"nodes": list(nodes.values()), "edges": edges}


@router.get("/search")
def search_kg(keyword: str, _: User = Depends(require_admin)):
    """根据关键词在 Neo4j 中模糊匹配相关三元组。"""
    gs = GraphStore()
    results = gs.search_related(keyword)
    return {"results": results}


@router.get("/entity-detail")
def get_entity_detail(name: str, _: User = Depends(require_admin)):
    """获取指定实体的出边/入边关系详情。"""
    gs = GraphStore()
    return gs.get_entity_detail(name)


@router.post("/rebuild")
def rebuild_kg(db: Session = Depends(get_db), _: User = Depends(require_admin)):
    """清空图谱后从已解析文档的 Chunk 中重新抽取三元组并写回。"""
    gs = GraphStore()
    gs.clear_all()

    docs = db.query(Document).filter(
        Document.is_deleted == 0, Document.status == "done"
    ).all()

    client = chromadb.PersistentClient(path="./chroma_db")
    collection = client.get_or_create_collection(name=settings.chroma_collection)

    total_triples = 0
    for doc in docs:
        try:
            results = collection.get(
                where={"doc_id": str(doc.id)},
                include=["documents"]
            )
            chunks = results.get("documents", [])
            if chunks:
                triples = DocumentService._extract_triples(chunks)
                if triples:
                    gs.save_triples(triples)
                    total_triples += len(triples)
        except Exception as e:
            print(f"[KG] rebuild error for doc {doc.id}: {e}")

    return {"message": f"图谱重建完成，处理 {len(docs)} 个文档，共抽取 {total_triples} 条三元组"}


class TripleBody(BaseModel):
    """三元组请求体：(主体, 关系, 客体)。"""
    subject: str
    relation: str
    object: str


@router.post("/triple/delete")
def delete_triple(body: TripleBody, _: User = Depends(require_admin)):
    """从图谱中删除指定三元组。"""
    gs = GraphStore()
    gs.delete_triple(body.subject, body.relation, body.object)
    return {"message": "三元组已删除"}


@router.post("/triple/add")
def add_triple(body: TripleBody, _: User = Depends(require_admin)):
    """手工添加一条三元组到图谱。"""
    gs = GraphStore()
    gs.save_triples([(body.subject, body.relation, body.object)])
    return {"message": "三元组已添加"}
