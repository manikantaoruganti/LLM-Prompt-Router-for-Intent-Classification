
# LLM Prompt Router for Intent Classification

## Overview

This project implements a production-style **AI routing service** using **FastAPI**. The application classifies a user’s intent and dynamically routes the request to specialized **LLM personas** that generate tailored responses.

Instead of using a single generic prompt for every request, the system first identifies the **user’s intent** and then selects a **domain-specific system prompt** (for example: coding help, writing assistance, data analysis, or career advice).

The project integrates the OpenAI API for both:

* **Intent classification**
* **Response generation**

The service is fully containerized using **Docker** and **Docker Compose**, making it easy to run locally or deploy in a consistent environment.

---

# Architecture Explanation

The system uses a **two-step LLM routing pipeline**:

1. **Intent Classification**
2. **Persona-based Response Generation**

First, the user's message is analyzed to determine its intent.
Then the request is routed to a specialized prompt designed for that intent.

This approach allows the system to produce **more relevant and expert-like responses** without requiring model fine-tuning.

---

# Intent Routing Flow

```mermaid
graph TD
    A[User Message] --> B{classify_intent()}
    B --> C[Intent JSON: intent, confidence]
    C --> D{route_and_respond()}
    D -- If unclear --> E[Clarification Question]
    D -- If clear --> F[Select Specialized Persona Prompt]
    F --> G[Final LLM Response]
    G --> H[Log routing decision to JSONL]
    E --> I[Return Response]
    G --> I
```

---

# System Workflow

### 1. User Message

The user sends a request to the API.

Example:

```
how do i sort a list in python
```

---

### 2. Intent Classification

The function `classify_intent()` sends the message to the LLM using a short prompt that asks the model to classify the intent.

Possible intents:

* `code`
* `data`
* `writing`
* `career`
* `unclear`

The classifier returns structured JSON like:

```json
{
  "intent": "code",
  "confidence": 0.95
}
```

---

### 3. Routing Logic

The `route_and_respond()` function uses the classified intent to decide what to do next.

If the intent is **unclear**, the system returns a clarification question.

Example:

```
Could you clarify whether you need help with coding, data analysis, writing, or career advice?
```

---

### 4. Persona Prompt Selection

If the intent is clear, the router selects a **specialized system prompt**.

Example personas:

| Intent  | Persona           |
| ------- | ----------------- |
| code    | Expert programmer |
| data    | Data analyst      |
| writing | Writing assistant |
| career  | Career mentor     |

---

### 5. Response Generation

The selected persona prompt and the user message are sent to the LLM to generate the final response.

---

### 6. Logging

Every request is logged to:

```
logs/route_log.jsonl
```

Each entry includes:

* timestamp
* classified intent
* confidence score
* user message
* final response

This allows monitoring and evaluation of routing performance.

---

# Project Structure

```
LLM-Prompt-Router/
│
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── README.md
├── .gitignore
├── .env.example
│
├── logs/
│   └── route_log.jsonl
│
├── src/
│   ├── main.py
│   ├── config.py
│   │
│   ├── api/
│   │   └── routes.py
│   │
│   ├── router/
│   │   ├── classifier.py
│   │   ├── responder.py
│   │   └── router_service.py
│   │
│   ├── prompts/
│   │   └── prompts.py
│   │
│   └── utils/
│       ├── json_parser.py
│       └── logger.py
│
└── tests/
    └── router_test.py
```

---

# Setup Instructions

## 1 Clone the Repository

```bash
git clone https://github.com/your-repo/llm-prompt-router.git
cd llm-prompt-router
```

---

## 2 Create Environment File

Copy the example environment file.

```bash
cp .env.example .env
```

Edit `.env` and add your API key.

```
OPENAI_API_KEY=sk-xxxxxxxxxxxxxxxxxxxx
MODEL_NAME=gpt-4o-mini
APP_PORT=8000
```

---

## 3 Install Dependencies (Local Run)

```bash
pip install -r requirements.txt
```

---

# Running with Docker

The easiest way to run the service is with Docker Compose.

## Build and Start

```bash
docker-compose up --build -d
```

The API will be available at:

```
http://localhost:8000
```

---

## View Logs

```bash
docker-compose logs -f api
```

---

## Stop Containers

```bash
docker-compose down
```

---

# API Usage

The service exposes a single endpoint.

```
POST /route
```

Example request:

```json
{
  "message": "how do i sort a list in python"
}
```

---

# Example Requests

### Code Intent

```bash
curl -X POST http://localhost:8000/route \
-H "Content-Type: application/json" \
-d '{"message": "how do i sort a list in python"}'
```

---

### Data Intent

```bash
curl -X POST http://localhost:8000/route \
-H "Content-Type: application/json" \
-d '{"message": "explain this sql query"}'
```

---

### Writing Intent

```bash
curl -X POST http://localhost:8000/route \
-H "Content-Type: application/json" \
-d '{"message": "this paragraph sounds awkward"}'
```

---

### Career Intent

```bash
curl -X POST http://localhost:8000/route \
-H "Content-Type: application/json" \
-d '{"message": "job interview tips"}'
```

---

### Unclear Intent

```bash
curl -X POST http://localhost:8000/route \
-H "Content-Type: application/json" \
-d '{"message": "hey"}'
```

---

# Example Response

````json
{
  "intent": "code",
  "confidence": 0.95,
  "response": "```python\nmy_list.sort()\n```"
}
````

---

# Example Log Entries

After running the API, logs will appear in:

```
logs/route_log.jsonl
```

Example entries:

```json
{"timestamp":"2023-10-27T10:00:00","intent":"code","confidence":0.91,"user_message":"how do i sort a list in python","final_response":"my_list.sort()"}
```

```json
{"timestamp":"2023-10-27T10:00:05","intent":"writing","confidence":0.88,"user_message":"this paragraph sounds awkward","final_response":"Try simplifying the sentence structure."}
```

```json
{"timestamp":"2023-10-27T10:00:10","intent":"unclear","confidence":0.0,"user_message":"hey","final_response":"Could you clarify whether you need help with coding, data analysis, writing, or career advice?"}
```

---

# Key Features

✔ Intent classification using LLM
✔ Dynamic prompt routing
✔ Persona-based response generation
✔ FastAPI REST API
✔ Docker containerization
✔ Structured JSON logging
✔ Modular project architecture

---

# Future Improvements

* Add more intent categories
* Introduce confidence thresholds
* Implement caching for repeated requests
* Add monitoring dashboards
* Improve automated testing coverage

---

# License

This project is intended for **educational and demonstration purposes**.
