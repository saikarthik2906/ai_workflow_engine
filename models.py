# models.py

from typing import Dict, Any, List, Optional
from pydantic import BaseModel

class NodeDefinition(BaseModel):
    id: str
    tool_name: str  # References a function in the registry

class EdgeDefinition(BaseModel):
    from_node: str
    to_node: str
    condition_key: Optional[str] = None # If set, checks state[condition_key] for next step
    condition_map: Optional[Dict[str, str]] = None # Maps value -> next_node_id

class GraphCreateRequest(BaseModel):
    nodes: List[NodeDefinition]
    edges: List[EdgeDefinition]
    start_node: str

class GraphRunRequest(BaseModel):
    graph_id: str
    initial_state: Dict[str, Any]