"""
Module for generating LLM responses based on a given system prompt and user message.
"""
from typing import Dict, Any
from openai import OpenAI, OpenAIError
from src.config import OPENAI_API_KEY, MODEL_NAME

class LLMResponder:
    """
    Generates responses using an OpenAI LLM based on a specific system prompt.
    """
    def __init__(self):
        self.client = OpenAI(api_key=OPENAI_API_KEY)
        self.model_name = MODEL_NAME

    def generate_response(self, message: str, system_prompt: str) -> str:
        """
        Generates a response from the LLM using a specialized system prompt.

        Args:
            message (str): The user's input message.
            system_prompt (str): The system prompt defining the LLM's persona/role.

        Returns:
            str: The generated LLM response.
        """
        try:
            response = self.client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": message}
                ],
                temperature=0.7, # Higher temperature for creative responses
            )
            return response.choices[0].message.content
        except OpenAIError as e:
            print(f"OpenAI API error during response generation: {e}")
            return f"An error occurred while generating a response: {e}"
        except Exception as e:
            print(f"An unexpected error occurred during response generation: {e}")
            return f"An unexpected error occurred: {e}"
