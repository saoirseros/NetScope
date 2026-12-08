from fastapi import FastAPI

app = FastAPI(
    title="NetScope API",
    description="Backend API for the NetScope network monitoring platform.",
    version="0.1.0",
)


@app.get("/health")
def health_check() -> dict[str, str]:
    return {"status": "ok"}
