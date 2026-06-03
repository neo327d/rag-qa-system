import chromadb
from chromadb.config import Settings

c = chromadb.HttpClient(host="localhost", port=8001, settings=Settings(allow_reset=True, anonymized_telemetry=False))
col = c.get_or_create_collection(name="rag_docs", metadata={"hnsw:space": "cosine"})
print("Collection count:", col.count())

# Sample chunks
result = col.get(limit=50)
for i, (cid, meta) in enumerate(zip(result["ids"][:10], result["metadatas"][:10])):
    print(f"  {cid}: doc_id={meta.get('doc_id')}, filename={str(meta.get('filename',''))[:40]}, page={meta.get('page')}")
print("...")

# Check what doc_ids exist
all_metas = col.get(limit=col.count())["metadatas"]
doc_ids = set(m.get("doc_id") for m in all_metas)
filenames = {}
for m in all_metas:
    did = m.get("doc_id")
    fn = m.get("filename", "")
    if did not in filenames:
        filenames[did] = fn
print(f"\nUnique doc_ids in ChromaDB: {len(doc_ids)}")
for did in sorted(doc_ids, key=int):
    print(f"  doc_id={did}: {str(filenames[did])[:50]}")
