import json
import urllib.request
import chromadb
from chromadb.config import Settings

# Check doc status
data = json.dumps({"username": "admin", "password": "123456"}).encode()
req = urllib.request.Request("http://localhost:8000/api/v1/auth/login", data=data, headers={"Content-Type": "application/json"})
token = json.loads(urllib.request.urlopen(req).read())["access_token"]
req = urllib.request.Request("http://localhost:8000/api/v1/documents", headers={"Authorization": f"Bearer {token}"})
docs = json.loads(urllib.request.urlopen(req).read())

failed = [d for d in docs if d["status"] == "failed"]
pending = [d for d in docs if d["status"] != "done"]
done_count = len(docs) - len(failed) - len(pending)

print(f"Total: {len(docs)}, Done: {done_count}, Failed: {len(failed)}, Pending: {len(pending)}")
if failed:
    for d in failed:
        print(f"  FAIL id={d['id']}: {str(d.get('error_msg',''))[:100]}")

# Check ChromaDB
c = chromadb.HttpClient(host="localhost", port=8001, settings=Settings(allow_reset=True, anonymized_telemetry=False))
col = c.get_or_create_collection(name="rag_docs", metadata={"hnsw:space": "cosine"})
print(f"ChromaDB chunks: {col.count()}")
