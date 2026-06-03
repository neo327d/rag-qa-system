"""One-shot script: start ChromaDB, reset collection, re-parse all docs."""
import subprocess, time, sys, os, json
import urllib.request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
VENV_PY = os.path.join(BASE_DIR, "..", ".venv311", "Scripts", "python.exe")
API_BASE = "http://localhost:8000"

def log(m):
    print(f"[reparse] {m}", flush=True)

# ── 1. start ChromaDB ──────────────────────────────────────
proc = subprocess.Popen(
    [VENV_PY, "-m", "uvicorn", "chromadb.app:app",
     "--host", "localhost", "--port", "8001"],
    cwd=BASE_DIR,
    stdout=subprocess.DEVNULL,
    stderr=subprocess.DEVNULL,
    creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0,
)
log(f"ChromaDB PID={proc.pid}, waiting for startup...")

for _ in range(30):
    time.sleep(1)
    try:
        r = urllib.request.urlopen("http://localhost:8001/api/v1/heartbeat", timeout=3)
        if r.status == 200:
            log("ChromaDB ready")
            break
    except Exception:
        continue
else:
    log("FAILED to start ChromaDB")
    proc.kill()
    sys.exit(1)

# ── 2. delete & re-create collection ───────────────────────
import chromadb
from chromadb.config import Settings
c = chromadb.HttpClient(host="localhost", port=8001,
                         settings=Settings(allow_reset=True, anonymized_telemetry=False))
for col in c.list_collections():
    log(f"Deleting collection {col.name}")
    c.delete_collection(col.name)
log("Creating collection rag_docs")
c.create_collection(name="rag_docs")

# ── 3. fetch docs in MySQL that need re-parsing ────────────
import requests

def get_docs_to_reparse():
    """Return a list of doc IDs whose status is 'done' or 'failed'."""
    resp = requests.get(f"{API_BASE}/api/documents/", timeout=10)
    resp.raise_for_status()
    docs = resp.json().get("data", [])
    ids = [d["id"] for d in docs if d["status"] in ("done", "failed")]
    log(f"Docs to re-parse (IDs): {ids}")
    return ids

# Wait for FastAPI to be up
for _ in range(20):
    try:
        ids = get_docs_to_reparse()
        break
    except requests.ConnectionError:
        log("Waiting for FastAPI on :8000...")
        time.sleep(2)
else:
    log("FastAPI not reachable")
    proc.kill()
    sys.exit(1)

# ── 4. re-parse each doc via DELETE+POST upload ────────────
files_to_upload = []
for doc_id in ids:
    resp = requests.get(f"{API_BASE}/api/documents/{doc_id}", timeout=10)
    resp.raise_for_status()
    doc = resp.json().get("data", {})
    if not doc:
        continue
    filepath = doc.get("file_path") or doc.get("filepath", "")
    if not filepath:
        continue
    abs_path = os.path.join(BASE_DIR, filepath) if not os.path.isabs(filepath) else filepath
    if os.path.exists(abs_path):
        files_to_upload.append((abs_path, doc_id, doc.get("filename", "unknown")))
    else:
        log(f"File not found for doc {doc_id}: {abs_path}")

log(f"Found {len(files_to_upload)} files to re-upload")

# Delete old docs via DELETE endpoint
for doc_id in ids:
    try:
        requests.delete(f"{API_BASE}/api/documents/{doc_id}", timeout=10)
        log(f"Deleted doc {doc_id}")
    except Exception as e:
        log(f"Delete doc {doc_id} failed: {e}")

# Upload each file
import hashlib, random
uploaded_ids = []
for filepath, old_id, fname in files_to_upload:
    with open(filepath, "rb") as f:
        content = f.read()
    # use random boundary to avoid caching
    boundary = "----" + hashlib.md5(str(random.random()).encode()).hexdigest()
    body = (
        f"--{boundary}\r\n"
        f'Content-Disposition: form-data; name="file"; filename="{os.path.basename(filepath)}"\r\n'
        f"Content-Type: application/octet-stream\r\n\r\n"
    ).encode("utf-8") + content + f"\r\n--{boundary}--\r\n".encode("utf-8")
    resp = requests.post(
        f"{API_BASE}/api/documents/upload",
        data=body,
        headers={"Content-Type": f"multipart/form-data; boundary={boundary}"},
        timeout=60,
    )
    if resp.status_code == 200:
        data = resp.json()
        new_id = data.get("data", {}).get("id", data.get("id"))
        uploaded_ids.append((new_id, fname))
        log(f"Uploaded {fname} -> id={new_id}")
    else:
        log(f"Upload {fname} FAILED: {resp.status_code} {resp.text[:200]}")

log(f"Uploaded {len(uploaded_ids)} files. Waiting for parsing to complete...")

# Wait for all to reach 'done' or 'failed'
time.sleep(3)
for _ in range(120):
    resp = requests.get(f"{API_BASE}/api/documents/", timeout=10)
    docs = resp.json().get("data", [])
    pending = [d for d in docs if d["status"] in ("pending", "processing")]
    if not pending:
        break
    time.sleep(5)

# Final summary
resp = requests.get(f"{API_BASE}/api/documents/", timeout=10)
docs = resp.json().get("data", [])
done = [d for d in docs if d["status"] == "done"]
failed = [d for d in docs if d["status"] == "failed"]
log(f"Done: {len(done)}, Failed: {len(failed)}")
for d in failed:
    log(f"  FAILED id={d['id']} name={d['filename']} error={d.get('error_msg', 'N/A')}")

log("All done. ChromaDB server is left running for you to test queries.")

# Keep the script running so ChromaDB stays alive
log("Press Ctrl+C to stop ChromaDB and exit")
try:
    while True:
        time.sleep(10)
except KeyboardInterrupt:
    proc.kill()
    log("Stopped ChromaDB")
