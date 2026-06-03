import json
import urllib.request
import sys

API_BASE = "http://localhost:8000/api/v1"

data = json.dumps({"username": "admin", "password": "123456"}).encode()
req = urllib.request.Request(f"{API_BASE}/auth/login", data=data, headers={"Content-Type": "application/json"})
token = json.loads(urllib.request.urlopen(req).read())["access_token"]

questions = [
    "政府采购法实施条例的主要内容是什么？",
    "差旅报销管理制度有哪些规定？",
    "企业安全生产费用提取和使用管理办法是什么？",
]

for q in questions:
    print(f"\n{'='*60}")
    print(f"Q: {q}")
    print(f"{'='*60}")
    chat_data = json.dumps({"question": q}).encode()
    req = urllib.request.Request(
        f"{API_BASE}/chat",
        data=chat_data,
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
    )
    try:
        resp = urllib.request.urlopen(req)
        result = json.loads(resp.read())
        answer = result.get("answer", "N/A")
        sources = result.get("sources", [])
        print(f"A: {answer[:300]}")
        print(f"Sources ({len(sources)}):")
        for s in sources:
            fn = s.get("filename", "?")
            print(f"  - doc_id={s.get('doc_id')} page={s.get('page')} file={fn[:50]}")
        print(f"Duration: {result.get('duration_ms')}ms")
    except urllib.error.HTTPError as e:
        err = e.read().decode("utf-8", errors="replace")
        print(f"ERROR {e.code}: {err[:200]}")
