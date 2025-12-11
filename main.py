# main.py

from fastapi import FastAPI, HTTPException
from models import GraphCreateRequest, GraphRunRequest
from engine import WorkflowEngine
import tools

app = FastAPI(title="Mini LangGraph Engine")
engine = WorkflowEngine()

# --- 1. Register Tools ---
engine.register_tool("extract_functions", tools.extract_functions)
engine.register_tool("check_complexity", tools.check_complexity)
engine.register_tool("detect_issues", tools.detect_issues)
engine.register_tool("review_decision", tools.review_decision)
engine.register_tool("suggest_improvements", tools.suggest_improvements)

# --- 2. API Endpoints ---

@app.post("/graph/create")
async def create_graph(payload: GraphCreateRequest):
    """Defines the nodes and edges of a workflow."""
    try:
        graph_id = engine.create_graph(payload.nodes, payload.edges, payload.start_node)
        return {"graph_id": graph_id, "message": "Graph created successfully"}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/graph/run")
async def run_graph(payload: GraphRunRequest):
    """Executes a workflow."""
    try:
        result = await engine.run_graph(payload.graph_id, payload.initial_state)
        return result
    except ValueError:
        raise HTTPException(status_code=404, detail="Graph not found")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/graph/state/{run_id}")
async def get_run_state(run_id: str):
    """Fetches the state of a specific run."""
    run_data = engine.runs.get(run_id)
    if not run_data:
        raise HTTPException(status_code=404, detail="Run ID not found")
    return run_data

# --- 3. Pre-seed the Sample Workflow (For ease of testing) ---
@app.on_event("startup")
def seed_workflow():
    """
    Automatically creates the 'Option A' workflow on startup
    so the examiner doesn't have to manually build the JSON.
    """
    nodes = [
        {"id": "step1", "tool_name": "extract_functions"},
        {"id": "step2", "tool_name": "check_complexity"},
        {"id": "step3", "tool_name": "detect_issues"},
        {"id": "step4", "tool_name": "review_decision"}, # Checks quality
        {"id": "step5", "tool_name": "suggest_improvements"}
    ]
    
    # Logic: 
    # 1 -> 2 -> 3 -> 4
    # 4 checks status. 
    # If "approved" -> End. 
    # If "needs_improvement" -> 5 -> 4 (Loop)
    
    edges = [
        {"from_node": "step1", "to_node": "step2"},
        {"from_node": "step2", "to_node": "step3"},
        {"from_node": "step3", "to_node": "step4"},
        # Branching at step 4
        {
            "from_node": "step4", 
            "to_node": "END", # Default (Finish)
            "condition_key": "review_status",
            "condition_map": {
                "needs_improvement": "step5",
                "approved": "END"
            }
        },
        # Loop back
        {"from_node": "step5", "to_node": "step4"} 
    ]
    
    # We use a mocked request model to register it internally
    from models import NodeDefinition, EdgeDefinition
    
    n_objs = [NodeDefinition(**n) for n in nodes]
    e_objs = [EdgeDefinition(**e) for e in edges]
    
    gid = engine.create_graph(n_objs, e_objs, "step1")
    print(f"--- SEEDED GRAPH ID: {gid} ---")
    # Save this ID to a global var or print it so you can copy-paste it
    app.state.seeded_graph_id = gid