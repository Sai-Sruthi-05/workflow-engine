from typing import Dict, Callable, Any

# Global tool registry
tool_registry: Dict[str, Callable] = {}

def register_tool(name: str):
    """Decorator to register a tool"""
    def decorator(func: Callable):
        tool_registry[name] = func
        return func
    return decorator

# Code Review Tools
@register_tool("extract_functions")
def extract_functions(state: Dict[str, Any]) -> Dict[str, Any]:
    """Extract functions from code"""
    code = state.get("code", "")
    
    # Simple function extraction (rule-based)
    functions = []
    lines = code.split("\n")
    
    for i, line in enumerate(lines):
        if line.strip().startswith("def "):
            func_name = line.split("def ")[1].split("(")[0].strip()
            functions.append({
                "name": func_name,
                "line": i + 1,
                "complexity": 1  # Default
            })
    
    return {
        "functions": functions,
        "function_count": len(functions)
    }

@register_tool("check_complexity")
def check_complexity(state: Dict[str, Any]) -> Dict[str, Any]:
    """Check code complexity"""
    functions = state.get("functions", [])
    code = state.get("code", "")
    
    total_complexity = 0
    for func in functions:
        # Simple complexity: count if/for/while statements
        complexity = code.count("if ") + code.count("for ") + code.count("while ")
        func["complexity"] = max(1, complexity // max(1, len(functions)))
        total_complexity += func["complexity"]
    
    avg_complexity = total_complexity / max(1, len(functions))
    
    return {
        "functions": functions,
        "avg_complexity": avg_complexity,
        "total_complexity": total_complexity
    }

@register_tool("detect_issues")
def detect_issues(state: Dict[str, Any]) -> Dict[str, Any]:
    """Detect basic code issues"""
    code = state.get("code", "")
    issues = []
    
    # Simple issue detection rules
    if "print(" in code:
        issues.append({"type": "debugging", "message": "Found print statements"})
    
    if "TODO" in code or "FIXME" in code:
        issues.append({"type": "incomplete", "message": "Found TODO/FIXME comments"})
    
    if code.count("\n") < 5:
        issues.append({"type": "readability", "message": "Code lacks proper formatting"})
    
    functions = state.get("functions", [])
    for func in functions:
        if func.get("complexity", 0) > 10:
            issues.append({
                "type": "complexity",
                "message": f"Function '{func['name']}' is too complex"
            })
    
    return {
        "issues": issues,
        "issue_count": len(issues)
    }

@register_tool("suggest_improvements")
def suggest_improvements(state: Dict[str, Any]) -> Dict[str, Any]:
    """Suggest code improvements"""
    issues = state.get("issues", [])
    suggestions = []
    
    for issue in issues:
        if issue["type"] == "debugging":
            suggestions.append("Remove debug print statements")
        elif issue["type"] == "complexity":
            suggestions.append("Refactor complex functions into smaller ones")
        elif issue["type"] == "incomplete":
            suggestions.append("Complete TODO items")
        elif issue["type"] == "readability":
            suggestions.append("Add proper code formatting and docstrings")
    
    return {
        "suggestions": suggestions,
        "suggestion_count": len(suggestions)
    }

@register_tool("calculate_quality_score")
def calculate_quality_score(state: Dict[str, Any]) -> Dict[str, Any]:
    """Calculate code quality score"""
    issue_count = state.get("issue_count", 0)
    function_count = state.get("function_count", 1)
    avg_complexity = state.get("avg_complexity", 1)
    
    # Simple scoring: start at 100, deduct points
    score = 100
    score -= issue_count * 10
    score -= max(0, (avg_complexity - 5) * 5)
    score = max(0, min(100, score))
    
    return {
        "quality_score": score,
        "passed_threshold": score >= state.get("threshold", 70)
    }