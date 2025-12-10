from typing import Dict, Callable, Optional, Any, List
from dataclasses import dataclass, field
import uuid

@dataclass
class Node:
    """Represents a single node in the workflow"""
    name: str
    function: Callable
    description: str = ""
    
@dataclass
class Edge:
    """Represents a connection between nodes"""
    from_node: str
    to_node: str
    condition: Optional[Callable[[Dict], bool]] = None
    
class WorkflowGraph:
    """Core workflow engine - manages nodes, edges, and execution flow"""
    
    def __init__(self, name: str = "workflow", description: str = ""):
        self.graph_id = str(uuid.uuid4())
        self.name = name
        self.description = description
        self.nodes: Dict[str, Node] = {}
        self.edges: List[Edge] = []
        self.entry_point: Optional[str] = None
        
    def add_node(self, name: str, function_name: str, description: str = ""):
        """Add a node to the graph"""
        from app.tools.registry import tool_registry
        
        if function_name not in tool_registry:
            raise ValueError(f"Function '{function_name}' not found in tool registry")
        
        function = tool_registry[function_name]
        self.nodes[name] = Node(name=name, function=function, description=description)
        
        # Set first node as entry point if not set
        if self.entry_point is None:
            self.entry_point = name
    
    def add_edge(self, from_node: str, to_node: str, condition: Optional[str] = None):
        """Add an edge between two nodes"""
        if from_node not in self.nodes:
            raise ValueError(f"Node '{from_node}' not found")
        if to_node not in self.nodes:
            raise ValueError(f"Node '{to_node}' not found")
        
        # Convert condition string to callable if provided
        condition_func = None
        if condition:
            condition_func = self._parse_condition(condition)
        
        self.edges.append(Edge(from_node, to_node, condition_func))
    
    def set_entry_point(self, node_name: str):
        """Set the entry point for the workflow"""
        if node_name not in self.nodes:
            raise ValueError(f"Node '{node_name}' not found")
        self.entry_point = node_name
    
    def get_next_nodes(self, current_node: str, state: Dict) -> List[str]:
        """Get the next nodes to execute based on current node and state"""
        next_nodes = []
        
        for edge in self.edges:
            if edge.from_node == current_node:
                # If condition exists, evaluate it
                if edge.condition is None or edge.condition(state):
                    next_nodes.append(edge.to_node)
        
        return next_nodes
    
    def _parse_condition(self, condition_str: str) -> Callable[[Dict], bool]:
        """Parse a condition string into a callable"""
        # Simple condition parser: "key > value" or "key < value" or "key == value"
        def condition_func(state: Dict) -> bool:
            try:
                # Evaluate the condition in the context of state
                return eval(condition_str, {"__builtins__": {}}, state)
            except:
                return False
        return condition_func