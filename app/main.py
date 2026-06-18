from fastapi import FastAPI

app = FastAPI(
    title="Twitter Clone API",
    description="Backend for Skillbox Python Advanced diploma project",
    version="0.1.0",
)


@app.get("/health")
async def health_check() -> dict[str, str]:
    return {"status": "ok"}
