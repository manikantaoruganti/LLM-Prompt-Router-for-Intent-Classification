"""
Integration tests for the LLM Prompt Router FastAPI service.
These tests call the live API endpoint to verify functionality.
"""
import pytest
import httpx
import os
import time

# Base URL for the FastAPI service (assuming it's running on localhost:8000)
# This should match the APP_PORT in .env
BASE_URL = os.getenv("TEST_API_URL", "http://localhost:8000/api")

# Test cases as specified in the requirements
TEST_MESSAGES = [
    "how do i sort a list in python", # code
    "explain this sql query",         # data
    "this paragraph sounds awkward",  # writing
    "job interview tips",             # career
    "average of numbers 12,45,23",    # data
    "help me improve writing",        # writing
    "fix this bug: for i in range(10) print(i)", # code
    "what is a pivot table",          # data
    "career advice",                  # career
    "rewrite this sentence professionally", # writing
    "hey",                            # unclear
    "can you write a poem",           # unclear (or writing, but likely unclear for specific personas)
    "my writing is too verbose",      # writing
    "structure a cover letter",       # career (or writing, but career context is stronger)
    "I need help with python and resume" # code (primary) or career (secondary) -> classifier should pick one
]

# Expected intent categories for each message (best guess for testing)
# The LLM might vary, so we'll check for expected categories or 'unclear'
EXPECTED_INTENTS = {
    "how do i sort a list in python": "code",
    "explain this sql query": "data",
    "this paragraph sounds awkward": "writing",
    "job interview tips": "career",
    "average of numbers 12,45,23": "data",
    "help me improve writing": "writing",
    "fix this bug: for i in range(10) print(i)": "code",
    "what is a pivot table": "data",
    "career advice": "career",
    "rewrite this sentence professionally": "writing",
    "hey": "unclear",
    "can you write a poem": "unclear", # Could be writing, but classifier might deem it too broad
    "my writing is too verbose": "writing",
    "structure a cover letter": "career", # More career-focused than general writing
    "I need help with python and resume": "code" # Python is a strong code indicator
}

@pytest.fixture(scope="module")
def api_client():
    """
    Provides an httpx client for making requests to the FastAPI service.
    Ensures the service is available before running tests.
    """
    # Give the Docker container a moment to start up
    time.sleep(5)
    client = httpx.Client(base_url=BASE_URL)
    try:
        # Verify the root endpoint is accessible
        response = client.get("/")
        response.raise_for_status()
        print(f"API is reachable at {BASE_URL}")
    except httpx.RequestError as e:
        pytest.fail(f"API not reachable at {BASE_URL}: {e}. Ensure Docker Compose is running.")
    yield client
    client.close()

@pytest.mark.parametrize("message", TEST_MESSAGES)
def test_route_endpoint(api_client: httpx.Client, message: str):
    """
    Tests the /route endpoint with various user messages.
    Verifies response structure, status code, and intent classification.
    """
    payload = {"message": message}
    response = api_client.post("/route", json=payload)

    assert response.status_code == 200, f"Expected status 200 for message: '{message}', got {response.status_code}"

    data = response.json()

    assert "intent" in data, f"Response missing 'intent' for message: '{message}'"
    assert "confidence" in data, f"Response missing 'confidence' for message: '{message}'"
    assert "response" in data, f"Response missing 'response' for message: '{message}'"

    assert isinstance(data["intent"], str), f"Intent is not a string for message: '{message}'"
    assert isinstance(data["confidence"], (float, int)), f"Confidence is not a number for message: '{message}'"
    assert isinstance(data["response"], str), f"Response is not a string for message: '{message}'"

    # Check confidence range
    assert 0.0 <= data["confidence"] <= 1.0, f"Confidence out of range for message: '{message}'"

    # Specific checks for 'unclear' intent
    if data["intent"] == "unclear":
        assert data["confidence"] == 0.0, f"Unclear intent should have 0.0 confidence for message: '{message}'"
        assert "clarify" in data["response"].lower(), f"Unclear response missing clarification for message: '{message}'"
    else:
        # For clear intents, check if it matches one of the expected categories
        assert data["intent"] in ["code", "data", "writing", "career"], \
            f"Unexpected intent '{data['intent']}' for message: '{message}'"
        assert data["confidence"] > 0.0, f"Clear intent should have confidence > 0.0 for message: '{message}'"

    # Optional: More specific intent matching (can be flaky with LLMs)
    # For robust testing, one might mock the LLM or use a broader assertion.
    # Here, we'll check if the classified intent is *one of* the plausible ones.
    expected_intent = EXPECTED_INTENTS.get(message)
    if expected_intent:
        if expected_intent == "unclear":
            assert data["intent"] == "unclear", \
                f"Expected 'unclear' intent for '{message}', got '{data['intent']}'"
        else:
            # Allow some flexibility for LLM classification, but ensure it's not 'unclear'
            assert data["intent"] != "unclear", \
                f"Expected a clear intent for '{message}', but got 'unclear'"
            # Further check if it's the *most likely* expected intent
            # This part can be adjusted based on desired strictness
            if data["intent"] != expected_intent:
                print(f"Warning: For message '{message}', expected intent '{expected_intent}', but got '{data['intent']}'.")

    # Check for non-empty response
    assert len(data["response"]) > 10, f"Response too short for message: '{message}'"
