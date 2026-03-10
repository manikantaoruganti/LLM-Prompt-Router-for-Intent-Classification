"""
Main FastAPI application entry point.
Initializes the FastAPI app and includes API routes.
"""
from fastapi import FastAPI
from src.api.routes import router as api_router
from src.config import APP_PORT
import uvicorn

app = FastAPI(
    title="LLM Prompt Router",
    description="An API service to classify user intent and route prompts to specialized LLM personas.",
    version="1.0.0",
)

app.include_router(api_router, prefix="/api")

@app.get("/", tags=["Root"])
async def read_root():
    """
    Root endpoint for the API.
    """
    return {"message": "Welcome to the LLM Prompt Router API! Visit /docs for API documentation."}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=APP_PORT)
