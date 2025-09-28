"""FastAPI main application setup for Tournament Bracket Viewer."""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from .api.tournament import router as tournament_router
from .api.battles import router as battles_router
from .services.state_manager import tournament_service


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan management."""
    # Startup: Initialize tournament
    print("🏆 Tournament Bracket Viewer starting...")
    tournament = tournament_service.get_current_tournament()
    print(f"📋 Initialized tournament: {tournament.name}")
    print(f"👥 Participants: {[c.name for c in tournament.colleagues]}")

    yield

    # Shutdown
    print("🏆 Tournament Bracket Viewer shutting down...")


# Create FastAPI application
app = FastAPI(
    title="Tournament Bracket Viewer API",
    description="HATEOAS API for managing tournament battles and bracket progression",
    version="1.0.0",
    lifespan=lifespan
)

# Configure CORS for frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],  # Next.js default
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(tournament_router)
app.include_router(battles_router)


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    tournament = tournament_service.get_current_tournament()
    return {
        "status": "healthy",
        "tournament": {
            "id": tournament.id,
            "status": tournament.status.value,
            "current_round": tournament.current_round.value,
            "participants": len(tournament.colleagues),
            "available_battles": len(tournament.get_available_battles())
        }
    }


@app.get("/docs")
async def get_api_docs():
    """Redirect to interactive API documentation."""
    return {"message": "Visit /docs for interactive API documentation"}


if __name__ == "__main__":
    import uvicorn

    print("🚀 Starting Tournament Bracket Viewer...")
    uvicorn.run(
        "src.main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )