from fastapi import FastAPI, HTTPException
from typing import Dict, Any
import uvicorn
from contextlib import asynccontextmanager

from app.models import GraphCreate, GraphRun, GraphResponse, RunResponse
from app.engine.graph import WorkflowGraph
from app.engine.executor import GraphExecutor
from app.workflows.code_review import create_code_review_workflow

# In-memory storage
graphs: Dict[str, WorkflowGraph] = {}
runs: Dict[str, Dict[str, Any]] = {}
executors: Dict[str, GraphExecutor] = {}

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Register example workflow
    example_graph = create_code_review_workflow()
    graphs["code_review_example"] = example_graph
    print("✓ Code review example workflow registered")
    yield
    # Cleanup
    graphs.clear()
    runs.clear()
    executors.clear()

app = FastAPI(
    title="Workflow Engine API",
    description="A minimal workflow engine for AI agents",
    version="1.0.0",
    lifespan=lifespan
)

@app.get("/")
async def root():
    return {
        "message": "Workflow Engine API",
        "version": "1.0.0",
        "endpoints": {
            "create_graph": "POST /graph/create",
            "run_graph": "POST /graph/run",
            "get_state": "GET /graph/state/{run_id}",
            "list_graphs": "GET /graphs"
        }
    }

@app.post("/graph/create", response_model=GraphResponse)
async def create_graph(graph_data: GraphCreate):
    """Create a new workflow graph"""
    try:
        graph = WorkflowGraph(
            name=graph_data.name,
            description=graph_data.description
        )
        
        # Add nodes
        for node_name, node_config in graph_data.nodes.items():
            graph.add_node(
                name=node_name,
                function_name=node_config.function_name,
                description=node_config.description
            )
        
        # Add edges
        for edge in graph_data.edges:
            graph.add_edge(
                from_node=edge.from_node,
                to_node=edge.to_node,
                condition=edge.condition
            )
        
        # Set entry point
        if graph_data.entry_point:
            graph.set_entry_point(graph_data.entry_point)
        
        graph_id = graph.graph_id
        graphs[graph_id] = graph
        
        return GraphResponse(
            graph_id=graph_id,
            name=graph.name,
            status="created",
            node_count=len(graph.nodes),
            edge_count=len(graph.edges)
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/graph/run", response_model=RunResponse)
async def run_graph(run_request: GraphRun):
    """Execute a workflow graph"""
    graph_id = run_request.graph_id
    
    if graph_id not in graphs:
        raise HTTPException(status_code=404, detail=f"Graph {graph_id} not found")
    
    try:
        graph = graphs[graph_id]
        executor = GraphExecutor(graph)
        
        # Execute the graph
        final_state, execution_log = await executor.execute(run_request.initial_state)
        
        run_id = executor.run_id
        runs[run_id] = {
            "graph_id": graph_id,
            "state": final_state,
            "log": execution_log,
            "status": "completed"
        }
        executors[run_id] = executor
        
        return RunResponse(
            run_id=run_id,
            graph_id=graph_id,
            status="completed",
            final_state=final_state,
            execution_log=execution_log
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Execution failed: {str(e)}")

@app.get("/graph/state/{run_id}")
async def get_run_state(run_id: str):
    """Get the current state of a workflow run"""
    if run_id not in runs:
        raise HTTPException(status_code=404, detail=f"Run {run_id} not found")
    
    return runs[run_id]

@app.get("/graphs")
async def list_graphs():
    """List all available graphs"""
    return {
        "graphs": [
            {
                "graph_id": gid,
                "name": graph.name,
                "description": graph.description,
                "node_count": len(graph.nodes)
            }
            for gid, graph in graphs.items()
        ]
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)