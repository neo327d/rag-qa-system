@echo off
cd /d "C:\Users\huhu\Desktop\openai\rag-qa-system\backend"
"C:\Users\huhu\Desktop\openai\rag-qa-system\.venv311\Scripts\uvicorn.exe" chromadb.app:app --host localhost --port 8001
