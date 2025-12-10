from pydantic import BaseModel, Field
from typing import Dict, Any, Optional, List

class NodeConfig(BaseModel):
    function_name: str
    description: str = ""

class EdgeConfig(BaseModel):
    from_node: str
    to_node: str
    condition: Optional[str] = None

class GraphCreate(BaseModel):
    name: str
    description: str = ""
    nodes: Dict[str, NodeConfig]
    edges: List[EdgeConfig]
    entry_point: Optional[str] = None

class GraphResponse(BaseModel):
    graph_id: str
    name: str
    status: str
    node_count: int
    edge_count: int

class GraphRun(BaseModel):
    graph_id: str
    initial_state: Dict[str, Any]

class RunResponse(BaseModel):
    run_id: str
    graph_id: str
    status: str
    final_state: Dict[str, Any]
    execution_log: List[Dict[str, Any]]