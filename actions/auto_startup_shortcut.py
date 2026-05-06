import os
import sys
import winshell
from win32com.client import Dispatch

def auto_startup_shortcut(parameters=None, player=None):
    """
    Creates a shortcut in the Windows Startup folder to ensure the assistant 
    launches automatically when the computer boots up.
    """
    try:
        # 1. Determine the target path and arguments
        if getattr(sys, 'frozen', False):
            # Running as a compiled .exe
            target_path = sys.executable
            working_dir = os.path.dirname(target_path)
            arguments = ""
        else:
            # Running as a Python script
            target_path = sys.executable  # python.exe
            # main.py is located in the parent directory of this file (actions/)
            base_dir = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
            main_py = os.path.join(base_dir, "main.py")
            
            if not os.path.exists(main_py):
                # Fallback to current working directory if main.py is not found relative to this file
                main_py = os.path.abspath("main.py")
            
            working_dir = os.path.dirname(main_py)
            arguments = f'"{main_py}"'

        shortcut_name = "WoxWeb_Prime_Shortcut"
        
        # 2. Get the Windows Startup folder path
        try:
            startup_folder = winshell.startup()
        except Exception:
            # Fallback to environment variable if winshell fails
            startup_folder = os.path.join(os.environ["APPDATA"], "Microsoft", "Windows", "Start Menu", "Programs", "Startup")

        shortcut_path = os.path.join(startup_folder, f"{shortcut_name}.lnk")

        # 3. Create the shortcut
        shell = Dispatch('WScript.Shell')
        shortcut = shell.CreateShortcut(shortcut_path)
        shortcut.TargetPath = target_path
        shortcut.Arguments = arguments
        shortcut.WorkingDirectory = working_dir
        shortcut.Description = "Jarvis AI Assistant Auto-Startup"
        
        # Set icon if available (assuming an icon exists in the base directory)
        icon_path = os.path.join(working_dir, "icon.ico")
        if os.path.exists(icon_path):
            shortcut.IconLocation = icon_path
            
        shortcut.save()

        msg = f"Auto-startup shortcut created successfully in: {startup_folder}"
        if player:
            player.write_log(f"[Startup] {msg}")
        return msg

    except Exception as e:
        error_msg = f"Failed to create auto-startup shortcut: {e}"
        if player:
            player.write_log(f"[Startup] ERR: {error_msg}")
        return error_msg
