# agent/recovery_patterns.py
import os
import sys
import subprocess
from pathlib import Path

def check_local_patterns(error_msg: str) -> dict | None:
    """
    Checks for common error patterns and returns a recovery strategy if found.
    """
    # 1. Permission Denied
    if "Permission denied" in error_msg or "Access is denied" in error_msg:
        path_match = next((p for p in error_msg.split("'") if "\\" in p or "/" in p), None)
        if path_match:
            new_path = str(Path.home() / "Documents" / Path(path_match).name)
            return {
                "decision": "replan",
                "reason": "Permission denied on target path.",
                "fix_suggestion": f"Try saving the file to '{new_path}' instead of the protected directory.",
                "user_message": "Access denied to that folder, sir. I'll try the Documents folder instead."
            }
        return {
            "decision": "replan",
            "reason": "Permission denied on target directory.",
            "fix_suggestion": "Use a non-protected directory like the user's Documents folder.",
            "user_message": "That folder is restricted, sir. I'll try a different location."
        }

    # 2. Module Missing
    if "No module named" in error_msg:
        module_name = error_msg.split("'")[1]
        return {
            "decision": "retry",
            "reason": f"Missing python module: {module_name}",
            "fix_suggestion": f"Install {module_name}",
            "max_retries": 1,
            "user_message": f"I'm missing the '{module_name}' library, sir. Installing it now.",
            "auto_fix": lambda: subprocess.check_call([sys.executable, "-m", "pip", "install", module_name])
        }

    return None
