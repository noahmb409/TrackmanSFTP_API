from fastapi import FastAPI
from app.routers import pitches

app = FastAPI(
    title="Trackman Baseball API",
    description="API for accessing and filtering Trackman pitch/hit tracking data via SFTP",
    version="1.0.0"
)

app.include_router(pitches.router, prefix="/pitches", tags=["Pitches"])

@app.get("/")
def root():
    return {"status": "Trackman API running"}
