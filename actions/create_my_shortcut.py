import os
import winshell
import sys

def create_my_shortcut(shortcut_name, target_path):
    try:
        desktop = winshell.desktop()
        path = os.path.join(desktop, f"{shortcut_name}.lnk")
        
        # Ensure target path exists (simplified check)
        if not os.path.exists(target_path):
            return f"Error: Target path does not exist: {target_path}"

        winshell.shortcut(
            path,
            target_path
        )
        return f"Shortcut '{shortcut_name}' created successfully at {desktop}"
    except Exception as e:
        return f"Error creating shortcut: {e}"
