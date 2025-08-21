from fastapi import APIRouter
from .movies import router as movies_router
from .users import router as users_router
from .recommendations import router as recommendations_router
from .auth import router as auth_router
from .lists import router as lists_router
from .dashboard import router as dashboard_router
from .health import router as health_router

# Create main API router
api_router = APIRouter()

# Include all routers
api_router.include_router(movies_router, prefix="/movies", tags=["movies"])
api_router.include_router(users_router, prefix="/users", tags=["users"])
api_router.include_router(recommendations_router, prefix="/recommendations", tags=["recommendations"])
api_router.include_router(auth_router, tags=["auth"])
api_router.include_router(lists_router, prefix="/lists", tags=["user lists"])
api_router.include_router(dashboard_router, prefix="/dashboard", tags=["dashboard"])
api_router.include_router(health_router, prefix="/health", tags=["health"])
