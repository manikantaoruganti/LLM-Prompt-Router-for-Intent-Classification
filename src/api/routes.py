"""
FastAPI routes for the LLM Prompt Router service.
Defines the API endpoints and handles request/response models.
"""
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, Any
from src.router.router_service import PromptRouterService

# Initialize the router service
router_service = PromptRouterService()

router = APIRouter()

class MessageRequest(BaseModel):
    """
    Pydantic model for the incoming message request.
    """
    message: str = Field(..., description="The user's input message for intent classification and response generation.")

class RouteResponse(BaseModel):
    """
    Pydantic model for the response from the /route endpoint.
    """
    intent: str = Field(..., description="The classified intent of the user's message.")
    confidence: float = Field(..., description="The confidence score of the intent classification (0.0 to 1.0).")
    response: str = Field(..., description="The LLM-generated response based on the classified intent.")

@router.post("/route", response_model=RouteResponse, summary="Route user message to specialized LLM persona")
async def route_message(request: MessageRequest) -> RouteResponse:
    """
    Receives a user message, classifies its intent, and routes it to a specialized
    LLM persona to generate a tailored response.
    """
    try:
        result = router_service.route_and_respond(request.message)
        return RouteResponse(**result)
    except Exception as e:
        print(f"Error processing route request: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error: {e}")
