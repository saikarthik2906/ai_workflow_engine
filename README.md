# Mini LangGraph Engine

A lightweight, pure-backend agent workflow engine built with Python and FastAPI. This project implements a directed graph execution system capable of defining nodes, edges, shared state, conditional branching, and looping.

It is designed with a strict separation of concerns:
* **Engine (`engine.py`):** Generic graph traversal logic (agnostic to the specific task).
* **Tools (`tools.py`):** Domain-specific logic (the "Agent" capabilities).
* **API (`main.py`):** The HTTP interface layer.

---

## 🚀 Features & Capabilities

This workflow engine supports the following core graph primitives:

1.  **Nodes:**
    * Each node represents a discrete step in the workflow.
    * Nodes are mapped to Python functions in a **Tool Registry**.
    * They read from and write to a shared **State** dictionary.

2.  **State Management:**
    * A dictionary (`Dict[str, Any]`) is passed through the graph.
    * Nodes modify this state safely (e.g., adding analysis results, updating scores).

3.  **Conditional Branching:**
    * Edges can be dynamic. The engine checks a specific key in the state (e.g., `review_status`) to determine the next node.
    * Example: `If "score" < 80 -> Go to "Improve"`, else `Go to "End"`.

4.  **Looping:**
    * Supports cyclic graphs where a workflow can revisit previous nodes until a condition is met (e.g., refining code until quality improves).

---

## 📂 Project Structure

The project prioritizes clarity and modularity:


/ai_workflow_engine
├── main.py            # FastAPI entry point & API routes
├── engine.py          # Core Graph Engine (State management, Traversal)
├── tools.py           # Tool Registry (The "Code Review" logic)
├── models.py          # Pydantic models for request/response validation
└── requirements.txt   # Project dependencies
🛠️ How to Run
1. Prerequisites
Python 3.8 or higher

pip (Python package manager)

2. Installation
Navigate to the project directory and install the required dependencies:

Bash

# 1. Create a virtual environment (Optional but recommended)
python3 -m venv venv
source venv/bin/activate  # On Windows use: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt
3. Start the Server
Run the FastAPI application using Uvicorn:

Bash

uvicorn main:app --reload
The server will start at: http://127.0.0.1:8000

🧪 Testing the Workflow
The project comes pre-seeded with Option A: Code Review Mini-Agent. You can test it immediately using the interactive API documentation.

Open Swagger UI: Go to http://127.0.0.1:8000/docs

Get the Graph ID: Check your terminal output where you ran uvicorn. Look for a line like: --- SEEDED GRAPH ID: <UUID_HERE> ---

Run the Graph:

Expand the POST /graph/run endpoint.

Click Try it out.

Paste the following JSON (replace <UUID_HERE> with your ID):

JSON

{
  "graph_id": "<UUID_HERE>",
  "initial_state": {
    "code": "def bad_code():\n    print('debug info')\n    return False",
    "quality_score": 30
  }
}
Click Execute.

Expected Output
The response will show the execution_log where the agent:

Detects the "print" statement issue.

Loops through the "Suggest Improvements" node.

Increases the quality_score.

Exits the loop once the score is satisfactory.

🔮 Future Improvements
If I had more time, I would implement the following features to make the engine production-ready:

Persistence Layer:

Currently, graphs and run states are stored in memory (Dict). I would replace this with SQLite or PostgreSQL to ensure data persists after server restarts.

Async/Parallel Execution:

While the code supports async definitions, the current loop awaits them sequentially. I would add support for asyncio.gather to run independent branches in parallel.

Streaming Logs:

Implement WebSockets to stream execution logs to the client in real-time, rather than waiting for the entire run to finish.

Error Handling Policies:

Add retry logic (e.g., "Retry node 3 times on failure") and a "Dead Letter Queue" for workflows that get stuck.
