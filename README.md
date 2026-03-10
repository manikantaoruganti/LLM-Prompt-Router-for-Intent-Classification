# LLM Prompt Router for Intent Classification

## Overview

This project implements a production-grade AI routing service using FastAPI, designed to classify user intent and route requests to specialized LLM personas. It leverages OpenAI's API for both intent classification and generating tailored responses. The service is containerized with Docker and Docker Compose, ensuring a consistent and runnable environment.

## Architecture Explanation

The core idea is to dynamically select the most appropriate LLM prompt based on the user's input message. This allows for highly specialized and effective responses without needing to fine-tune models for every specific task.

### Intent Routing Diagram

```mermaid
graph TD
    A[User Message] --> B{classify_intent()};
    B --> C{Intent JSON {intent, confidence}};
    C --> D{route_and_respond()};
    D -- "If unclear" --> E[Clarification Question];
    D -- "If clear" --> F[Select Specialized Persona Prompt];
    F --> G[Final LLM Response];
    G --> H[Log routing decision to JSONL];
    E --> I[Return Response];
    G --> I;
```

1.  **User Message**: The initial input from the user.
2.  **`classify_intent()`**: An LLM call (using a short, focused prompt) to determine the user's primary intent (e.g., `code`, `data`, `writing`, `career`, `unclear`). It returns a JSON object with the classified intent and a confidence score.
3.  **`route_and_respond()`**: This function takes the user message and the classified intent.
    *   If the intent is `unclear`, it returns a predefined clarification question.
    *   Otherwise, it selects a specific "persona" system prompt corresponding to the classified intent (e.g., "Expert programmer" for `code` intent).
4.  **Specialized Persona Prompt**: The selected system prompt, designed to guide the LLM to act as a specialist in that domain.
5.  **Final LLM Response**: The LLM generates a response based on the user message and the specialized persona prompt.
6.  **Log Routing Decision**: Every routing decision, including the user message, classified intent, confidence, and final response, is logged to `logs/route_log.jsonl` for auditing and evaluation.

## Setup Instructions

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/your-repo/llm-prompt-router.git
    cd llm-prompt-router
    ```

2.  **Create `.env` file:**
    Copy the example environment file and fill in your OpenAI API key.
    ```bash
    cp .env.example .env
    ```
    Edit `.env` and replace `your_key_here` with your actual OpenAI API Key.
    ```ini
    OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
    MODEL_NAME=gpt-4o-mini
    APP_PORT=8000
    ```

3.  **Install dependencies (if running locally without Docker):**
    ```bash
    pip install -r requirements.txt
    ```

## Docker Run Instructions

The easiest way to run the service is using Docker Compose.

1.  **Build and run the Docker containers:**
    ```bash
    docker-compose up --build -d
    ```
    This command builds the Docker image, creates the container, and runs it in detached mode. The API will be accessible on `http://localhost:8000`.

2.  **Check logs:**
    ```bash
    docker-compose logs -f api
    ```

3.  **Stop the service:**
    ```bash
    docker-compose down
    ```

## API Usage Examples

The service exposes a single `POST /route` endpoint.

**Endpoint:** `POST http://localhost:8000/route`

**Request Body:**
```json
{
  "message": "Your user message here"
}
```

**Example using `curl`:**

1.  **Code Intent:**
    ```bash
    curl -X POST http://localhost:8000/route \
      -H "Content-Type: application/json" \
      -d '{"message": "how do i sort a list in python"}'
    ```

2.  **Data Intent:**
    ```bash
    curl -X POST http://localhost:8000/route \
      -H "Content-Type: application/json" \
      -d '{"message": "explain this sql query"}'
    ```

3.  **Writing Intent:**
    ```bash
    curl -X POST http://localhost:8000/route \
      -H "Content-Type: application/json" \
      -d '{"message": "this paragraph sounds awkward"}'
    ```

4.  **Career Intent:**
    ```bash
    curl -X POST http://localhost:8000/route \
      -H "Content-Type: application/json" \
      -d '{"message": "job interview tips"}'
    ```

5.  **Unclear Intent:**
    ```bash
    curl -X POST http://localhost:8000/route \
      -H "Content-Type: application/json" \
      -d '{"message": "hey"}'
    ```

**Expected Response Structure:**
```json
{
  "intent": "code",
  "confidence": 0.95,
  "response": "```python\nmy_list = [3, 1, 4, 1, 5, 9, 2, 6]\nmy_list.sort() # Sorts in-place\n# Or: sorted_list = sorted(my_list) # Returns a new sorted list\n```"
}
```

## Sample Log Entries

After making requests, you will find log entries in `logs/route_log.jsonl`.

```json
{"timestamp": "2023-10-27T10:00:00.123456", "intent": "code", "confidence": 0.91, "user_message": "how do i sort a list in python", "final_response": "```python\nmy_list.sort()\n```"}
{"timestamp": "2023-10-27T10:00:05.678901", "intent": "writing", "confidence": 0.88, "user_message": "this paragraph sounds awkward", "final_response": "The paragraph could benefit from clearer topic sentences and smoother transitions between ideas."}
{"timestamp": "2023-10-27T10:00:10.112233", "intent": "unclear", "confidence": 0.0, "user_message": "hey", "final_response": "Could you clarify whether you need help with coding, data analysis, writing, or career advice?"}
```
