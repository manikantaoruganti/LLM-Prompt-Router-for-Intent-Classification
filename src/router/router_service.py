"""
Core routing service that orchestrates intent classification and response generation.
"""
from typing import Dict, Any
from src.router.classifier import IntentClassifier
from src.router.responder import LLMResponder
from src.prompts.prompts import (
    CODE_PROMPT, DATA_PROMPT, WRITING_PROMPT, CAREER_PROMPT, UNCLEAR_RESPONSE
)
from src.utils.logger import log_route_decision

class PromptRouterService:
    """
    Manages the entire prompt routing process:
    1. Classifies user intent.
    2. Selects an appropriate LLM persona prompt.
    3. Generates a final response.
    4. Logs the routing decision.
    """
    def __init__(self):
        self.classifier = IntentClassifier()
        self.responder = LLMResponder()
        self.prompt_map: Dict[str, str] = {
            "code": CODE_PROMPT,
            "data": DATA_PROMPT,
            "writing": WRITING_PROMPT,
            "career": CAREER_PROMPT,
        }

    def route_and_respond(self, message: str) -> Dict[str, Any]:
        """
        Classifies the user's intent and generates a tailored LLM response.

        Args:
            message (str): The user's input message.

        Returns:
            Dict[str, Any]: A dictionary containing the classified intent, confidence,
                            and the final LLM-generated response.
        """
        intent_object = self.classifier.classify_intent(message)
        intent = intent_object.get("intent", "unclear")
        confidence = intent_object.get("confidence", 0.0)
        final_response = ""

        if intent == "unclear":
            final_response = UNCLEAR_RESPONSE
        else:
            system_prompt = self.prompt_map.get(intent)
            if system_prompt:
                final_response = self.responder.generate_response(message, system_prompt)
            else:
                # Fallback if intent is recognized but no prompt is mapped (shouldn't happen with current setup)
                final_response = UNCLEAR_RESPONSE
                intent = "unclear"
                confidence = 0.0

        # Log the routing decision
        log_route_decision({
            "intent": intent,
            "confidence": confidence,
            "user_message": message,
            "final_response": final_response
        })

        return {
            "intent": intent,
            "confidence": confidence,
            "response": final_response
        }
