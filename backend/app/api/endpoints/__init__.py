from app.api.endpoints.auth import router as auth_router
from app.api.endpoints.users import router as users_router
from app.api.endpoints.documents import router as documents_router
from app.api.endpoints.chat import router as chat_router
from app.api.endpoints.dashboard import router as dashboard_router
from app.api.endpoints.config import router as config_router
from app.api.endpoints.kg import router as kg_router

__all__ = [
    "auth_router", "users_router", "documents_router",
    "chat_router", "dashboard_router", "config_router",
    "kg_router",
]
