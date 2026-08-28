from fastapi import FastAPI

from app.api.v1.routes import router as v1_router

app = FastAPI(title="Python LMS API", version="0.1.0")
app.include_router(v1_router, prefix="/api/v1")


@app.get("/health", tags=["health"])
def health_check() -> dict[str, str]:
    return {"status": "ok"}
