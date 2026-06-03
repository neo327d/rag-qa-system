import sys, time, requests, os
sys.stdout.reconfigure(encoding='utf-8')

API = "http://localhost:8000"
CHROMA_HOST = "localhost"
CHROMA_PORT = 8001

# 1. Login
r = requests.post(f"{API}/api/v1/auth/login", json={"username": "admin", "password": "123456"}, timeout=10)
if r.ok:
    TOKEN = r.json()["access_token"]
    print(f"Token: {TOKEN[:30]}...")
else:
    print(f"Login failed: {r.text}")
    sys.exit(1)
HEADERS = {"Authorization": f"Bearer {TOKEN}"}

# 2. Delete all existing documents from MySQL
r = requests.get(f"{API}/api/v1/documents/", headers=HEADERS, timeout=10)
docs = r.json()
if isinstance(docs, list):
    for doc in docs:
        did = doc["id"]
        rd = requests.delete(f"{API}/api/v1/documents/{did}", headers=HEADERS, timeout=10)
        print(f"DEL doc {did}: {rd.status_code}")
else:
    print(f"Unexpected response: {str(docs)[:200]}")

# 3. Collect files from imports/ directory
BASE = os.path.dirname(os.path.abspath(__file__))
imports_dir = os.path.join(BASE, "imports")
all_files = []
for root, dirs, fnames in os.walk(imports_dir):
    for fn in fnames:
        ext = os.path.splitext(fn)[1].lower()
        if ext in (".md", ".xlsx", ".pdf", ".docx"):
            all_files.append(os.path.join(root, fn))
print(f"Files to upload: {len(all_files)}")

# 4. Re-upload all files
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
        print(f"  OK {fname} -> id={new_id}")
    else:
        print(f"  FAIL {fname}: {r.status_code} {r.text[:100]}")

# 5. Wait for parsing
print("Waiting for parsing to finish...")
for _ in range(300):
    r = requests.get(f"{API}/api/v1/documents/", headers=HEADERS, timeout=10)
    docs = r.json()
    if not isinstance(docs, list):
        print(f"  Unexpected: {str(docs)[:100]}")
        continue
    pending = [d for d in docs if d["status"] in ("pending", "processing")]
    if not pending:
        break
    time.sleep(5)

done = [d for d in docs if d["status"] == "done"]
failed = [d for d in docs if d["status"] == "failed"]
print(f"Done: {len(done)}, Failed: {len(failed)}")
for d in failed:
    print(f"  FAILED id={d['id']} name={d['filename']} error={d.get('error_msg', 'N/A')}")
print(f"Total: {len(docs)}")
