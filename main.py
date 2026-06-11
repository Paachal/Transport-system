from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from app.routers import routes
from app.config import get_settings
import os

settings = get_settings()

app = FastAPI(
    title="AI Transit Route Recommender",
    description="Recommends optimal public transport routes using ORS + AI scoring",
    version="1.0.0",
)

# ── CORS ──
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Static files ──
static_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), "static")
if os.path.exists(static_dir):
    app.mount("/static", StaticFiles(directory=static_dir), name="static")

# ── Routers ──
app.include_router(routes.router)


# ── Serve frontend ──
@app.get("/", include_in_schema=False)
async def serve_frontend():
    index_path = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "static", "index.html"
    )
    if os.path.exists(index_path):
        return FileResponse(index_path)
    return {"message": "Frontend not found. Place index.html in /static/"}


# ── Health check ──
@app.get("/health", tags=["system"])
async def health_check():
    ors_key_set = bool(
        settings.ors_api_key and settings.ors_api_key != "your_ors_api_key_here"
    )
    return {
        "status": "ok",
        "service": "AI Transit Route Recommender",
        "version": "1.0.0",
        "environment": settings.app_env,
        "ors_configured": ors_key_set,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host=settings.app_host,
        port=settings.app_port,
        reload=True,
    )