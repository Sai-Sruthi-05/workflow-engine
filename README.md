# Workflow Engine - AI Agent System

A minimal but powerful workflow engine for building AI agent systems, similar to LangGraph.

## Features

- **Graph-based workflow execution**: Define nodes and edges to create complex workflows
- **Conditional branching**: Route execution based on state conditions
- **Loop support**: Iterate until conditions are met
- **State management**: Shared state flows through the entire workflow
- **Tool registry**: Register and reuse Python functions as workflow nodes
- **REST API**: FastAPI-based endpoints for creating and running workflows
- **Async execution**: Support for async node functions

## Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the server
python -m app.main

# Or with uvicorn
uvicorn app.main:app --reload
```

## API Endpoints

### Create a Graph
```bash
POST /graph/create
```

### Run a Graph
```bash
POST /graph/run
{
  "graph_id": "code_review_example",
  "initial_state": {
    "code": "def hello():\n    print('hello')",
    "threshold": 70
  }
}
```

### Get Run State
```bash
GET /graph/state/{run_id}
```

## Example Workflow: Code Review

The included code review workflow demonstrates:
1. **Extract functions** - Parse code and identify functions
2. **Check complexity** - Analyze code complexity
3. **Detect issues** - Find potential problems
4. **Suggest improvements** - Generate recommendations
5. **Calculate score** - Rate code quality
6. **Loop** - Repeat if quality is below threshold

## Architecture

```
app/
├── main.py           # FastAPI application
├── models.py         # Pydantic models
├── engine/
│   ├── graph.py      # Workflow graph engine
│   ├── executor.py   # Execution engine
│   └── state.py      # State management
├── tools/
│   └── registry.py   # Tool registry
└── workflows/
    └── code_review.py # Example workflow
```

## What It Supports

✅ Sequential execution
✅ Conditional branching
✅ Loops with termination conditions
✅ Shared state across nodes
✅ Tool registration and reuse
✅ Execution logging
✅ Async node support

## Future Improvements

- WebSocket support for real-time execution streaming
- Persistent storage (PostgreSQL/MongoDB)
- Parallel node execution
- More sophisticated graph visualization
- Error recovery and retry mechanisms
- Graph versioning
- Background task execution with Celery
- More complex conditional logic (AND/OR operators)
- Graph composition (sub-graphs)

## Testing

```bash
# Test the API
curl -X POST "http://localhost:8000/graph/run" \
  -H "Content-Type: application/json" \
  -d '{
    "graph_id": "code_review_example",
    "initial_state": {
      "code": "def calculate(x, y):\n    return x + y",
      "threshold": 70
    }
  }'
```