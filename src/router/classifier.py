"""
Module for classifying user intent using an LLM.
"""
import json
from typing import Dict, Any
from openai import OpenAI, OpenAIError
from src.config import OPENAI_API_KEY, MODEL_NAME
from src.prompts.prompts import CLASSIFIER_PROMPT
from src.utils.json_parser import safe_parse_json

class IntentClassifier:
    """
    Classifies user messages into predefined intents using an OpenAI LLM.
    Handles LLM calls, JSON parsing, and error recovery.
    """
    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.model_name = MODEL_NAME

    def classify_intent(self, message: str) -> Dict[str, Any]:
        """
        Classifies the user's intent by calling the OpenAI API.

        Args:
            message (str): The user's input message.

        Returns:
            Dict[str, Any]: A dictionary containing the classified intent and confidence.
                            Returns {"intent": "unclear", "confidence": 0.0} on failure.
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": CLASSIFIER_PROMPT},
                    {"role": "user", "content": message}
                ],
                temperature=0.0, # Low temperature for classification
                response_format={"type": "json_object"}
            )
            llm_output = response.choices[0].message.content
            
            parsed_json = safe_parse_json(llm_output)

            if parsed_json and "intent" in parsed_json and "confidence" in parsed_json:
                # Ensure confidence is a float
                try:
                    parsed_json["confidence"] = float(parsed_json["confidence"])
                except (ValueError, TypeError):
                    parsed_json["confidence"] = 0.0 # Default if conversion fails
                return parsed_json
            else:
                return {"intent": "unclear", "confidence": 0.0}

        except OpenAIError as e:
            print(f"OpenAI API error during classification: {e}")
            return {"intent": "unclear", "confidence": 0.0}
        except Exception as e:
            print(f"An unexpected error occurred during classification: {e}")
            return {"intent": "unclear", "confidence": 0.0}
