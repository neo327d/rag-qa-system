import json
import urllib.request
import chromadb
from chromadb.config import Settings
import dashscope

DASHSCOPE_API_KEY = "sk-329fad6b0c524138b5ed4e504d2e25a0"
dashscope.api_key = DASHSCOPE_API_KEY

question = "差旅报销管理制度有哪些规定？"
resp = dashscope.TextEmbedding.call(
    model="text-embedding-v2",
    input=[question],
)
if resp.status_code != 200:
    print(f"Embedding API failed: {resp}")
    exit()

query_emb = resp.output["embeddings"][0]["embedding"]
print(f"Query embedding OK, dim={len(query_emb)}")

# Search in ChromaDB
c = chromadb.HttpClient(host="localhost", port=8001, settings=Settings(allow_reset=True, anonymized_telemetry=False))
col = c.get_or_create_collection(name="rag_docs", metadata={"hnsw:space": "cosine"})
print(f"Collection count: {col.count()}")

results = col.query(query_embeddings=[query_emb], n_results=10)
documents = results["documents"][0]
metadatas = results["metadatas"][0]
distances = results["distances"][0]

print(f"\nTop 10 results:")
for i, (doc, meta, dist) in enumerate(zip(documents, metadatas, distances)):
    print(f"\n  [{i+1}] dist={dist:.4f} doc_id={meta.get('doc_id')} page={meta.get('page')}")
    print(f"       file={str(meta.get('filename',''))[:50]}")
    print(f"       text: {doc[:120]}...")
