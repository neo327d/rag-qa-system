# 企业智能问答系统 (RAG QA System)

基于 RAG 架构的企业级智能问答系统，支持私有文档上传、向量检索、大模型生成式问答及知识图谱管理。

## 技术栈

| 层级 | 技术 |
|------|------|
| 前端 | Vue 3 + Element Plus + ECharts |
| 后端 | Python 3.11+ FastAPI |
| 向量库 | ChromaDB 0.4.24 |
| 图数据库 | Neo4j 3.5.5 |
| 关系库 | MySQL 8.0 |
| 大模型 | 通义千问 qwen3.7-max / text-embedding-v3 |

## 快速开始

### 1. 启动基础设施

```bash
cd deploy
docker compose up -d
```

### 2. 启动后端

```bash
cd backend
pip install poetry
poetry install
poetry run uvicorn app.main:app --reload --port 8000
```

### 3. 启动前端

```bash
cd frontend
npm install
npm run dev
```

访问 http://localhost:3000 即可使用。

## 项目结构

```
rag-qa-system/
├── backend/                 # FastAPI 后端
│   ├── app/
│   │   ├── api/endpoints/   # API 路由
│   │   ├── core/            # 配置与数据库
│   │   ├── models/          # SQLAlchemy 模型
│   │   ├── schemas/         # Pydantic 请求/响应
│   │   ├── services/        # 业务逻辑
│   │   └── utils/           # 工具类
│   └── uploads/             # 文档存储
├── frontend/                # Vue 3 前端
│   └── src/
│       ├── api/             # HTTP 请求封装
│       ├── views/           # 页面组件
│       └── router/          # 路由
└── deploy/                  # 部署配置
    ├── docker-compose.yml
    └── sql/init.sql
```

## API 概览

| 模块 | 路径 | 说明 |
|------|------|------|
| 认证 | `/api/v1/auth/*` | 注册、登录 |
| 用户 | `/api/v1/users/*` | 用户管理 |
| 文档 | `/api/v1/documents/*` | 知识库管理 |
| 问答 | `/api/v1/chat/*` | 智能问答 |
| 工作台 | `/api/v1/dashboard/*` | 数据统计 |
| 配置 | `/api/v1/config/*` | 系统配置 |
| 图谱 | `/api/v1/kg/*` | 知识图谱 |
