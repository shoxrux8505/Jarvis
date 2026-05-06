import os
import winshell
from win32com.client import Dispatch

def create_shortcut(shortcut_name, target_path, icon_path=None):
    desktop = winshell.desktop()
    path = os.path.join(desktop, f"{shortcut_name}.lnk")
    shell = Dispatch('WScript.Shell')
    shortcut = shell.CreateShortcut(path)
    shortcut.Targetpath = target_path
    if icon_path:
        shortcut.IconLocation = icon_path
    shortcut.save()
    return f"Shortcut '{shortcut_name}' created on desktop."
