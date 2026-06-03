"""Upload all files from imports/, wait for parsing, then test Q&A."""
import sys, time, os, requests

API = "http://localhost:8000"

# 1. login
r = requests.post(f"{API}/api/v1/auth/login", json={"username": "admin", "password": "123456"}, timeout=10)
token = r.json()["access_token"]
headers = {"Authorization": f"Bearer {token}"}
print("Logged in", file=sys.stderr)

# 2. delete all existing docs first
r = requests.get(f"{API}/api/v1/documents/", headers=headers, timeout=10)
for d in r.json():
    did = d["id"]
    requests.delete(f"{API}/api/v1/documents/{did}", headers=headers, timeout=10)
    sys.stdout.buffer.write(f"DEL {did}\n".encode("utf-8"))

# 3. upload all files from imports/
BASE = os.path.dirname(os.path.abspath(__file__))
imports_dir = os.path.join(BASE, "imports")
all_files = []
for root, dirs, fnames in os.walk(imports_dir):
    for fn in fnames:
        ext = os.path.splitext(fn)[1].lower()
        if ext in (".md", ".xlsx", ".pdf", ".docx"):
            all_files.append(os.path.join(root, fn))
print(f"Files: {len(all_files)}", file=sys.stderr)

for fp in all_files:
    fname = os.path.basename(fp)
    with open(fp, "rb") as f:
        r = requests.post(
            f"{API}/api/v1/documents/upload",
            files={"file": (fname, f)},
            headers=headers,
            timeout=120,
        )
    if r.ok:
        data = r.json()
        sys.stdout.buffer.write(f"OK {fname} -> id={data.get('id','?')}\n".encode("utf-8"))
    else:
        sys.stdout.buffer.write(f"FAIL {fname}: {r.status_code}\n".encode("utf-8"))
    sys.stdout.flush()

# 4. wait for parsing
print("Waiting for parsing...", file=sys.stderr)
for _ in range(180):
    r = requests.get(f"{API}/api/v1/documents/", headers=headers, timeout=10)
    docs = r.json()
    if not isinstance(docs, list):
        continue
    pending = [d for d in docs if d["status"] in ("pending", "processing")]
    if not pending:
        break
    time.sleep(5)

done = [d for d in docs if d["status"] == "done"]
failed = [d for d in docs if d["status"] == "failed"]
print(f"Done: {len(done)}, Failed: {len(failed)}", file=sys.stderr)
for d in failed:
    sys.stdout.buffer.write(f"FAILED id={d['id']} name={d['filename']} error={d.get('error_msg','N/A')}\n".encode("utf-8"))
