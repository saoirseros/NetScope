from fastapi import FastAPI

from app.api.diagnostics import router as diagnostics_router

app = FastAPI(
    title="NetScope API",
    description="Backend API for the NetScope network monitoring platform.",
    version="0.1.0",
)

app.include_router(diagnostics_router)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
