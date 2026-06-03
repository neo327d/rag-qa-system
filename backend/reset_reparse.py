"""Reset ChromaDB collection and re-parse all done/failed documents."""
import sys, time, requests

API = "http://localhost:8000"
CHROMA_HOST = "localhost"
CHROMA_PORT = 8001
TOKEN = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiIxIiwicm9sZSI6ImFkbWluIiwiZXhwIjoxNzgwMTI0NTExfQ.FtwTLvDUI9XPmIP2fVF6oEFcWuY8vbl1GC07lqX0zDI"
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

# ── 1. delete ChromaDB collection ──
import chromadb
from chromadb.config import Settings
c = chromadb.HttpClient(host=CHROMA_HOST, port=CHROMA_PORT,
                         settings=Settings(allow_reset=True, anonymized_telemetry=False))
for col in c.list_collections():
    print(f"Delete collection: {col.name}")
    c.delete_collection(col.name)
print("Creating collection: rag_docs")
c.create_collection(name="rag_docs")

# ── 2. delete existing docs in MySQL ──
r = requests.get(f"{API}/api/v1/documents/", headers=HEADERS, timeout=10)
docs = r.json()  # API returns list directly on success
if isinstance(docs, list):
    for doc in docs:
        did = doc["id"]
        r = requests.delete(f"{API}/api/v1/documents/{did}", headers=HEADERS, timeout=10)
        print(f"DELETE doc {did}: {r.status_code}")
else:
    print(f"Unexpected response: {str(docs)[:200]}")

# ── 3. collect files from imports/ directory ──
import os
BASE = os.path.dirname(os.path.abspath(__file__))
imports_dir = os.path.join(BASE, "imports")
all_files = []
for root, dirs, fnames in os.walk(imports_dir):
    for fn in fnames:
        ext = os.path.splitext(fn)[1].lower()
        if ext in (".md", ".xlsx", ".pdf", ".docx"):
            all_files.append(os.path.join(root, fn))
print(f"Files to upload: {len(all_files)}")

# ── 4. re-upload ──
for filepath in all_files:
    fname = os.path.basename(filepath)
    if not os.path.exists(filepath):
        print(f"  NOT FOUND: {filepath}")
        continue
    with open(filepath, "rb") as f:
        content = f.read()
    r = requests.post(
        f"{API}/api/v1/documents/upload",
        files={"file": (fname, content)},
        headers=HEADERS,
        timeout=120,
    )
    if r.ok:
        data = r.json()
        new_id = data.get("id") if isinstance(data, dict) else None
        sys.stdout.buffer.write(f"  OK {fname} -> id={new_id}\n".encode("utf-8"))
    else:
        sys.stdout.buffer.write(f"  FAIL {fname}: {r.status_code} {r.text[:100]}\n".encode("utf-8"))

# ── 5. wait for parsing to finish ──
print("Waiting for parsing...")
for _ in range(180):
    r = requests.get(f"{API}/api/v1/documents/", headers=HEADERS, timeout=10)
    docs = r.json()
    if not isinstance(docs, list):
        print(f"  Unexpected response: {str(docs)[:100]}")
        continue
    pending = [d for d in docs if d["status"] in ("pending", "processing")]
    if not pending:
        break
    time.sleep(5)

done = [d for d in docs if d["status"] == "done"]
failed = [d for d in docs if d["status"] == "failed"]
print(f"Done: {len(done)}, Failed: {len(failed)}")
for d in failed:
    msg = f"  FAILED id={d['id']} name={d['filename']} error={d.get('error_msg', 'N/A')}\n"
    sys.stdout.buffer.write(msg.encode("utf-8"))
