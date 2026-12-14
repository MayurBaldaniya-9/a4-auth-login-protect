import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI

from supabase_client import initialize_supabase_client


logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialize_supabase_client()
    logger.info("Server running and connected to Supabase")
    yield


app = FastAPI(
    title="FlyRank A4 Auth API",
    description="Supabase authentication with protected FastAPI routes.",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/")
def read_root():
    return {"message": "Auth API is running"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=int(os.getenv("PORT", "8001")))
