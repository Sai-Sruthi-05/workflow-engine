from app.engine.graph import WorkflowGraph

def create_code_review_workflow() -> WorkflowGraph:
    """Create the code review workflow"""
    graph = WorkflowGraph(
        name="code_review",
        description="Automated code review workflow"
    )
    
    # Add nodes
    graph.add_node("extract", "extract_functions", "Extract functions from code")
    graph.add_node("complexity", "check_complexity", "Analyze code complexity")
    graph.add_node("detect", "detect_issues", "Detect code issues")
    graph.add_node("suggest", "suggest_improvements", "Suggest improvements")
    graph.add_node("score", "calculate_quality_score", "Calculate quality score")
    
    # Add edges
    graph.add_edge("extract", "complexity")
    graph.add_edge("complexity", "detect")
    graph.add_edge("detect", "suggest")
    graph.add_edge("suggest", "score")
    
    # Add loop: if quality score is below threshold, go back to detect
    graph.add_edge("score", "detect", "not passed_threshold and _iterations < 5")
    
    graph.set_entry_point("extract")
    
    return graph