import chromadb
from chromadb.config import Settings
import json
import urllib.request
import sys

API_BASE = "http://localhost:8000/api/v1"

# 1. Reset ChromaDB collection
print("[1/3] Resetting ChromaDB collection...")
c = chromadb.HttpClient(host="localhost", port=8001, settings=Settings(allow_reset=True, anonymized_telemetry=False))
try:
    c.delete_collection("rag_docs")
    print("  Collection deleted")
except Exception as e:
    print(f"  Collection delete: {e}")

col = c.get_or_create_collection(name="rag_docs", metadata={"hnsw:space": "cosine"})
print(f"  Collection re-created. Count: {col.count()}")

# 2. Login
print("\n[2/3] Logging in...")
data = json.dumps({"username": "admin", "password": "123456"}).encode()
req = urllib.request.Request(f"{API_BASE}/auth/login", data=data, headers={"Content-Type": "application/json"})
token = json.loads(urllib.request.urlopen(req).read())["access_token"]
print("  OK")

# 3. Re-parse all current documents
print("\n[3/3] Re-parsing all documents (17-20 original, 50-116 imported)...")
req = urllib.request.Request(f"{API_BASE}/documents", headers={"Authorization": f"Bearer {token}"})
docs = json.loads(urllib.request.urlopen(req).read())

# Only re-parse valid docs (not the stale ones with percent-encoded names)
valid_ids = []
for d in docs:
    did = d["id"]
    fn = d["filename"]
    if did >= 50 or did <= 20:
        valid_ids.append(did)

print(f"  Found {len(valid_ids)} valid documents to re-parse")

for did in valid_ids:
    try:
        req = urllib.request.Request(
            f"{API_BASE}/documents/{did}/reparse",
            method="POST",
            headers={"Authorization": f"Bearer {token}"},
        )
        urllib.request.urlopen(req)
        print(f"  OK: id={did}")
    except Exception as e:
        print(f"  FAIL: id={did} - {e}")

print(f"\nAll {len(valid_ids)} documents queued for re-parsing.")
print("This may take a few minutes. The embedding API will be used.")
