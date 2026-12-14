import logging
import os
from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse

from auth_routes import router as auth_router
from protected_routes import protected_router, public_router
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
app.include_router(auth_router)
app.include_router(public_router)
app.include_router(protected_router)


@app.exception_handler(HTTPException)
async def handle_http_exception(request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": exc.detail},
        headers=exc.headers,
    )


@app.exception_handler(RequestValidationError)
async def handle_validation_error(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=400,
        content={"error": "Invalid request body"},
    )


@app.get("/")
def read_root():
    return {"message": "Auth API is running"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("main:app", host="0.0.0.0", port=int(os.getenv("PORT", "8001")))
