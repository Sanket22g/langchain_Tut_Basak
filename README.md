# LangChain + Groq Tutorial (`langchain_Tut_Basak`)

A beginner-friendly Python tutorial project demonstrating how to send chat requests to the **Groq API** using **LangChain** and the **`openai/gpt-oss-120b`** model, managed with **`uv`**.

---

## What is LangChain?

**LangChain** is an open-source framework for building applications powered by Large Language Models (LLMs). Instead of writing raw HTTP requests for every AI provider, LangChain gives you:

- **Unified model interfaces** (e.g., `ChatGroq` from `langchain-groq`) so switching models or providers requires minimal code changes.
- **Structured chat messages**:
  - `SystemMessage` — sets the assistant's behavior, role, or rules.
  - `HumanMessage` — represents what the user asks.
  - `AIMessage` — represents what the model replied (used to preserve conversation memory).
- **Consistent execution methods**:
  - `.invoke(messages)` — sends a request and waits for the complete response.
  - `.stream(messages)` — sends a request and yields response chunks in real time as they are generated.

---

## How Requests Work Here

Each script sends a chat request to Groq's inference API using `ChatGroq(model="openai/gpt-oss-120b")` and reads your `GROQ_API_KEY` from `.env` via `python-dotenv`.

### 1. Single Request (`main.py`)
Sends one prompt with a `SystemMessage` and `HumanMessage`, waits for the full answer using `llm.invoke(messages)`, and prints `response.content`.

### 2. Streaming Request (`streaming.py`)
Sends one prompt and iterates over `llm.stream(messages)`. Instead of waiting for the entire reply before printing anything, each chunk (`chunk.content`) is printed immediately with `end="", flush=True`.

### 3. Multi-Turn Chat Loop (`while_use.py`)
Uses a `while True:` loop so you can chat continuously (type `exit` or `quit` to stop):
1. Appends your input as a `HumanMessage` to `messages`.
2. Streams the reply from `llm.stream(messages)` while collecting the full text.
3. Appends the assistant's reply as an `AIMessage` to `messages` so the model remembers earlier turns in the conversation.

---

## Setup & Usage

### Prerequisites
- Python `>=3.12`
- [`uv`](https://docs.astral.sh/uv/)
- A Groq API key from [console.groq.com](https://console.groq.com/)

### 1. Install Dependencies
```powershell
uv sync
```
*(Packages included in `pyproject.toml`: `langchain`, `langchain-groq`, and `python-dotenv`.)*

### 2. Configure Environment Variables
Create a `.env` file in the project root (ignored by Git via `.gitignore`):
```env
GROQ_API_KEY=your_groq_api_key_here
```

### 3. Run the Examples
- **Single message (`invoke`):**
  ```powershell
  uv run main.py
  ```
- **Single message (`stream`):**
  ```powershell
  uv run streaming.py
  ```
- **Interactive multi-turn chat (`while` + `stream` + memory):**
  ```powershell
  uv run while_use.py
  ```

---

## Built By

**Built by [Sanket22g](https://github.com/Sanket22g) — thanks to Basak**

- **Language & Package Manager:** Python 3.12+ & `uv`
- **Framework:** LangChain (`langchain`, `langchain-core`, `langchain-groq`)
- **Inference Provider & Model:** Groq API — `openai/gpt-oss-120b`
