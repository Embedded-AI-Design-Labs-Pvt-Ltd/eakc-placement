from fastapi import FastAPI
from app.routers import placement
app = FastAPI(title="EAKC Placement", version="1.0.0")
app.include_router(placement.router, prefix="/api/v1")
@app.get("/api/health")
def health():
    return {"status": "ok", "service": "eakc-placement"}

