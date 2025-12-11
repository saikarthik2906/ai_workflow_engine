# tools.py

import random

# --- Option A: Code Review Mini-Agent Tools ---

def extract_functions(state: dict):
    """Parses code to find function definitions."""
    code = state.get("code", "")
    # Mock logic: split by 'def ' to pretend we found functions
    func_count = code.count("def ")
    return {"functions_found": func_count, "analysis_log": [f"Found {func_count} functions"]}

def check_complexity(state: dict):
    """Calculates a fake complexity score."""
    # Mock logic: Longer code = higher complexity
    code_len = len(state.get("code", ""))
    complexity = min(100, int(code_len / 5)) 
    return {"complexity_score": complexity}

def detect_issues(state: dict):
    """Generates issues based on complexity."""
    complexity = state.get("complexity_score", 0)
    current_issues = state.get("issues", [])
    
    if complexity > 50:
        current_issues.append("Code is too complex.")
    if "print" in state.get("code", ""):
        current_issues.append("Avoid using print statements in production.")
        
    return {"issues": current_issues, "issue_count": len(current_issues)}

def review_decision(state: dict):
    """
    Acts as a router decision maker.
    Returns a status string used by the graph edge condition.
    """
    score = state.get("quality_score", 0)
    if score >= 80:
        return {"review_status": "approved"}
    return {"review_status": "needs_improvement"}

def suggest_improvements(state: dict):
    """Simulates an agent fixing the code."""
    # Increment quality score to simulate improvement (ensures loop eventually ends)
    current_score = state.get("quality_score", 0)
    new_score = current_score + 20 
    
    logs = state.get("analysis_log", [])
    logs.append(f"Auto-fixed issues. Quality increased from {current_score} to {new_score}.")
    
    return {"quality_score": new_score, "issues": []} # Clear issues