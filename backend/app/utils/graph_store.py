"""
Neo4j 图数据库操作封装：单例 Driver + 三元组 CRUD / 查询 / 统计。

节点统一使用 ``Entity`` 标签，关系统一使用 ``RELATION`` 类型并以
``type`` 属性保存原始谓词。
"""
from neo4j import GraphDatabase
from app.core.config import settings


class GraphStore:
    """知识图谱访问层，使用单例 Driver 复用连接。"""

    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance.driver = GraphDatabase.driver(
                settings.neo4j_uri,
                auth=(settings.neo4j_user, settings.neo4j_password),
            )
        return cls._instance

    def close(self):
        """关闭 Driver；通常在应用退出时调用。"""
        self.driver.close()

    def save_triples(self, triples: list[tuple[str, str, str]]):
        """使用 ``MERGE`` 幂等保存三元组 ``(主体, 关系, 客体)``。"""
        with self.driver.session() as session:
            for subj, rel, obj in triples:
                session.run(
                    """
                    MERGE (a:Entity {name: $subj})
                    MERGE (b:Entity {name: $obj})
                    MERGE (a)-[r:RELATION {type: $rel}]->(b)
                    """,
                    subj=subj, rel=rel, obj=obj,
                )

    def search_related(self, keyword: str, limit: int = 10) -> list[dict]:
        """在主/客实体名上做 ``CONTAINS`` 模糊匹配，返回相关三元组。"""
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (a:Entity)-[r]->(b:Entity)
                WHERE a.name CONTAINS $keyword OR b.name CONTAINS $keyword
                RETURN a.name AS subject, r.type AS relation, b.name AS object
                LIMIT $limit
                """,
                keyword=keyword, limit=limit,
            )
            return [dict(record) for record in result]

    def get_all_triples(self, limit: int = 500) -> list[dict]:
        """取图中所有三元组的上限条数，用于可视化。"""
        with self.driver.session() as session:
            result = session.run(
                """
                MATCH (a:Entity)-[r]->(b:Entity)
                RETURN a.name AS subject, r.type AS relation, b.name AS object
                LIMIT $limit
                """,
                limit=limit,
            )
            return [dict(record) for record in result]

    def get_entity_detail(self, name: str) -> dict:
        """获取指定实体的出边/入边关系详情。"""
        with self.driver.session() as session:
            outgoing = session.run(
                """
                MATCH (a:Entity)-[r]->(b:Entity)
                WHERE a.name = $name
                RETURN r.type AS relation, b.name AS target
                ORDER BY r.type
                """,
                name=name,
            )
            incoming = session.run(
                """
                MATCH (a:Entity)-[r]->(b:Entity)
                WHERE b.name = $name
                RETURN a.name AS source, r.type AS relation
                ORDER BY r.type
                """,
                name=name,
            )
            return {
                "entity": name,
                "outgoing": [dict(record) for record in outgoing],
                "incoming": [dict(record) for record in incoming],
            }

    def get_stats(self) -> dict:
        """返回 ``{"entities": 实体数, "relations": 关系数}``。"""
        with self.driver.session() as session:
            entities = session.run("MATCH (e:Entity) RETURN count(e) AS count").single()
            relations = session.run("MATCH ()-[r]->() RETURN count(r) AS count").single()
            return {
                "entities": entities["count"] if entities else 0,
                "relations": relations["count"] if relations else 0,
            }

    def delete_triple(self, subj: str, rel: str, obj: str):
        """按主/谓/客精确删除单条关系。"""
        with self.driver.session() as session:
            session.run(
                """
                MATCH (a:Entity {name: $subj})-[r:RELATION {type: $rel}]->(b:Entity {name: $obj})
                DELETE r
                """,
                subj=subj, rel=rel, obj=obj,
            )

    def clear_all(self):
        """清空图谱中全部节点和关系（用于图谱重建）。"""
        with self.driver.session() as session:
            session.run("MATCH (n) DETACH DELETE n")
