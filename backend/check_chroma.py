import chromadb
from chromadb.config import Settings
c = chromadb.HttpClient(host='localhost', port=8001, settings=Settings(allow_reset=True, anonymized_telemetry=False))
cols = c.list_collections()
print('Collections:', [col.name for col in cols])
for col in cols:
    cnt = col.count()
    print(f'  {col.name}: {cnt} items')
    if cnt > 0:
        sample = col.peek()
        if sample["embeddings"]:
            print(f'  first embedding dim: {len(sample["embeddings"][0])}')
    col_info = col.get(limit=1)
    if col_info["metadatas"]:
        print(f'  sample metadata: {col_info["metadatas"][0]}')
