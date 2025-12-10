import asyncio
import uuid
from typing import Dict, Any, List, Tuple
from datetime import datetime

class GraphExecutor:
    """Executes a workflow graph with state management and logging"""
    
    def __init__(self, graph):
        self.graph = graph
        self.run_id = str(uuid.uuid4())
        self.execution_log: List[Dict[str, Any]] = []
        self.max_iterations = 100  # Prevent infinite loops
        
    async def execute(self, initial_state: Dict[str, Any]) -> Tuple[Dict, List]:
        """Execute the workflow graph"""
        state = initial_state.copy()
        current_node = self.graph.entry_point
        iteration = 0
        visited_path = []
        
        self._log("start", f"Starting workflow execution at node: {current_node}", state)
        
        while current_node and iteration < self.max_iterations:
            iteration += 1
            visited_path.append(current_node)
            
            # Get the node
            node = self.graph.nodes.get(current_node)
            if not node:
                self._log("error", f"Node '{current_node}' not found", state)
                break
            
            # Execute the node
            try:
                self._log("execute", f"Executing node: {current_node}", state)
                
                # Run the node function (can be async or sync)
                if asyncio.iscoroutinefunction(node.function):
                    result = await node.function(state)
                else:
                    result = node.function(state)
                
                # Update state with result
                if result:
                    state.update(result)
                
                self._log("complete", f"Completed node: {current_node}", state)
                
            except Exception as e:
                self._log("error", f"Error in node '{current_node}': {str(e)}", state)
                raise
            
            # Get next nodes based on edges and conditions
            next_nodes = self.graph.get_next_nodes(current_node, state)
            
            if not next_nodes:
                # No more nodes to execute
                self._log("end", f"Workflow completed at node: {current_node}", state)
                break
            elif len(next_nodes) == 1:
                # Single path
                current_node = next_nodes[0]
            else:
                # Multiple paths (branching) - take first valid one
                current_node = next_nodes[0]
                self._log("branch", f"Branching to node: {current_node}", state)
        
        if iteration >= self.max_iterations:
            self._log("warning", "Max iterations reached - possible infinite loop", state)
        
        state["_visited_path"] = visited_path
        state["_iterations"] = iteration
        
        return state, self.execution_log
    
    def _log(self, event_type: str, message: str, state: Dict):
        """Add an entry to the execution log"""
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "event_type": event_type,
            "message": message,
            "state_snapshot": {k: v for k, v in state.items() if not k.startswith("_")}
        }
        self.execution_log.append(log_entry)