import sys; sys.path.insert(0, '.')
from app.core.database import SessionLocal
from app.models.document import Document
from neo4j import GraphDatabase
from app.core.config import settings

db = SessionLocal()
docs = db.query(Document).filter(Document.is_deleted == 0).order_by(Document.id.desc()).all()
print('文档总数:', len(docs))
for d in docs:
    print(f'  id={d.id}  name={d.filename}  status={d.status}  chunks={d.chunk_count}  err={d.error_msg}')
db.close()

driver = GraphDatabase.driver(settings.neo4j_uri, auth=(settings.neo4j_user, settings.neo4j_password))
with driver.session() as s:
    e = s.run('MATCH (e:Entity) RETURN count(e) AS c').single()
    r = s.run('MATCH ()-[x]->() RETURN count(x) AS c').single()
    print(f'Neo4j: {e["c"]} entities, {r["c"]} relations')
driver.close()
