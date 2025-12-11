# engine.py

import asyncio
import uuid
from typing import Dict, Any, Callable, List, Optional
from models import NodeDefinition, EdgeDefinition

# Type alias for state
State = Dict[str, Any]

class WorkflowEngine:
    def __init__(self):
        # In-memory storage
        self.graphs: Dict[str, Dict] = {} 
        self.tool_registry: Dict[str, Callable] = {}
        self.runs: Dict[str, Any] = {}

    def register_tool(self, name: str, func: Callable):
        """Register a python function to be used by nodes."""
        self.tool_registry[name] = func

    def create_graph(self, nodes: List[NodeDefinition], edges: List[EdgeDefinition], start_node: str) -> str:
        graph_id = str(uuid.uuid4())
        
        # Convert list of edges to an adjacency map for O(1) lookups
        # Structure: { "node_id": { "default": "next_node", "conditions": {...} } }
        adjacency_map = {}
        
        for edge in edges:
            if edge.from_node not in adjacency_map:
                adjacency_map[edge.from_node] = {"default": None, "conditions": None}
            
            if edge.condition_key:
                adjacency_map[edge.from_node]["key"] = edge.condition_key
                adjacency_map[edge.from_node]["conditions"] = edge.condition_map
            else:
                adjacency_map[edge.from_node]["default"] = edge.to_node

        self.graphs[graph_id] = {
            "nodes": {n.id: n.tool_name for n in nodes},
            "edges": adjacency_map,
            "start_node": start_node
        }
        return graph_id

    async def run_graph(self, graph_id: str, initial_state: State) -> Dict[str, Any]:
        if graph_id not in self.graphs:
            raise ValueError("Graph not found")

        graph = self.graphs[graph_id]
        current_node_id = graph["start_node"]
        state = initial_state.copy()
        
        # Execution Log
        run_id = str(uuid.uuid4())
        logs = []
        step_count = 0
        MAX_STEPS = 50 # Circuit breaker to prevent infinite loops

        self.runs[run_id] = {"status": "running", "state": state, "logs": logs}

        while current_node_id and step_count < MAX_STEPS:
            step_count += 1
            
            # 1. Get Tool
            tool_name = graph["nodes"].get(current_node_id)
            if not tool_name:
                break # End of graph

            tool_func = self.tool_registry.get(tool_name)
            if not tool_func:
                logs.append(f"Error: Tool {tool_name} not found.")
                break

            # 2. Execute Node logic
            try:
                # Log execution
                logs.append(f"Executing {current_node_id} (Tool: {tool_name})")
                
                # Run the tool (support async or sync)
                if asyncio.iscoroutinefunction(tool_func):
                    updates = await tool_func(state)
                else:
                    updates = tool_func(state)
                
                # Update State
                if updates:
                    state.update(updates)
                
                # Update live view
                self.runs[run_id]["state"] = state

            except Exception as e:
                logs.append(f"Error in {current_node_id}: {str(e)}")
                break

            # 3. Determine Next Node (Routing)
            edge_info = graph["edges"].get(current_node_id)
            
            if not edge_info:
                current_node_id = None # End of workflow
            elif edge_info.get("conditions"):
                # Branching logic
                key = edge_info["key"]
                val = str(state.get(key)) # Get value from state
                # Check map, fallback to default if not found
                current_node_id = edge_info["conditions"].get(val, edge_info["default"])
            else:
                # Linear flow
                current_node_id = edge_info["default"]

        self.runs[run_id]["status"] = "completed"
        self.runs[run_id]["steps_taken"] = step_count
        return self.runs[run_id]