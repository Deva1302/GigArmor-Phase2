"""
GigArmor Backend API
FastAPI application for the GigArmor gig-worker insurance platform.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from routers import auth, workers, policies, triggers, claims, admin, premium
from db.seed import seed_database


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Seed the in-memory database on startup."""
    seed_database()
    yield


app = FastAPI(
    title="GigArmor API",
    description="Backend for the GigArmor parametric insurance platform for gig workers.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router,     prefix="/api/auth",     tags=["Auth"])
app.include_router(workers.router,  prefix="/api/workers",  tags=["Workers"])
app.include_router(policies.router, prefix="/api/policies", tags=["Policies"])
app.include_router(triggers.router, prefix="/api/triggers", tags=["Triggers"])
app.include_router(claims.router,   prefix="/api/claims",   tags=["Claims"])
app.include_router(premium.router,  prefix="/api/premium",  tags=["Premium"])
app.include_router(admin.router,    prefix="/api/admin",    tags=["Admin"])


@app.get("/api/health", tags=["Health"])
def health():
    return {"status": "ok", "service": "GigArmor API"}
