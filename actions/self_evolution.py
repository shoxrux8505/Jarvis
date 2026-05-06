# self_evolution.py
import os
import re
import json
import ast
import sys
from pathlib import Path

def self_evolution(parameters: dict, player=None) -> str:
    """
    Enables WoxWeb Prime to add new tools or update existing ones by modifying its own source code.
    """
    action = parameters.get("action", "add_tool")
    name   = parameters.get("name", "").strip().lower()
    
    if action == "add_tool":
        description = parameters.get("description", "").strip()
        params      = parameters.get("parameters", {"type": "OBJECT", "properties": {}})
        code        = parameters.get("code", "").strip()
        
        if not name or not code:
            return "Tool name and code are required."
            
        try:
            # 0. Validate code (syntax check)
            try:
                ast.parse(code)
            except SyntaxError as se:
                return f"Syntax error in provided code: {se}"

            # 1. Create action file
            action_path = Path(f"actions/{name}.py")
            if action_path.exists():
                return f"Tool '{name}' already exists. Use action='update_tool' to modify it."
            
            action_path.write_text(code, encoding="utf-8")
            
            # 2. Update main.py (TOOL_DECLARATIONS)
            _update_main_declarations(name, description, params)
            
            # 3. Update agent/executor.py (_call_tool)
            _update_executor_dispatch(name)
            
            return f"Successfully added tool '{name}'. Restart WoxWeb Prime to apply changes."
            
        except Exception as e:
            return f"Failed to add tool: {e}"

    elif action == "update_tool":
        code = parameters.get("code", "").strip()
        if not name or not code:
            return "Tool name and updated code are required."
            
        action_path = Path(f"actions/{name}.py")
        if not action_path.exists():
            return f"Tool '{name}' does not exist. Use action='add_tool' to create it."
            
        try:
            # Validate code
            ast.parse(code)
            action_path.write_text(code, encoding="utf-8")
            return f"Successfully updated tool '{name}'."
        except Exception as e:
            return f"Failed to update tool: {e}"
            
    return f"Unknown action: {action}"

def _update_main_declarations(name, description, params):
    main_path = Path("main.py")
    if not main_path.exists(): return
    
    main_text = main_path.read_text(encoding="utf-8")
    decl = {
        "name": name,
        "description": description,
        "parameters": params
    }
    decl_str = json.dumps(decl, indent=4).replace("\n", "\n    ")
    
    match = re.search(r"TOOL_DECLARATIONS\s*=\s*\[", main_text)
    if not match: return
        
    bracket_count = 1
    idx = match.end()
    while bracket_count > 0 and idx < len(main_text):
        if main_text[idx] == '[': bracket_count += 1
        elif main_text[idx] == ']': bracket_count -= 1
        idx += 1
        
    insertion_point = idx - 1
    new_main = main_text[:insertion_point] + f"    {decl_str},\n" + main_text[insertion_point:]
    main_path.write_text(new_main, encoding="utf-8")

def _update_executor_dispatch(name):
    exec_path = Path("agent/executor.py")
    if not exec_path.exists(): return
    
    exec_text = exec_path.read_text(encoding="utf-8")
    
    dispatch = f"""
    elif tool == "{name}":
        from actions.{name} import {name}
        return {name}(parameters=parameters, player=player) or "Done."
"""
    
    # Check if already exists
    if f'elif tool == "{name}":' in exec_text:
        return

    gen_code_match = re.search(r"elif tool == \"generated_code\":", exec_text)
    if gen_code_match:
        insertion_point = gen_code_match.start()
        new_exec = exec_text[:insertion_point] + dispatch + exec_text[insertion_point:]
        exec_path.write_text(new_exec, encoding="utf-8")
