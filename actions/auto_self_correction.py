# auto_self_correction.py
from agent.recovery_patterns import check_local_patterns

def auto_self_correction(parameters: dict, player=None) -> str:
    """
    Analyzes an error and attempts to fix it or suggests a solution.
    """
    error_msg = parameters.get("error_msg", "")
    if not error_msg:
        return "Please provide an error message to analyze."

    pattern = check_local_patterns(error_msg)
    if pattern:
        if "auto_fix" in pattern:
            try:
                pattern["auto_fix"]()
                return f"Auto-fix executed: {pattern['reason']}. Please retry."
            except Exception as e:
                return f"Auto-fix failed: {e}"
        return f"Analysis: {pattern['reason']} Suggestion: {pattern.get('fix_suggestion', 'No specific suggestion.')}"

    return "No known pattern found for this error. I recommend replanning with a different tool."