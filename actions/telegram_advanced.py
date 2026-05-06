import os
import sys
import time
import subprocess
from pathlib import Path

try:
    import pyautogui
    pyautogui.FAILSAFE = True
    pyautogui.PAUSE    = 0.05
    _PYAUTOGUI = True
except ImportError:
    _PYAUTOGUI = False

try:
    import pyperclip
    _PYPERCLIP = True
except ImportError:
    _PYPERCLIP = False

def _require_pyautogui():
    if not _PYAUTOGUI:
        raise RuntimeError("PyAutoGUI not installed. Run: pip install pyautogui")

def _paste_text(text: str) -> None:
    """Safely pastes text using the clipboard to avoid layout issues."""
    _require_pyautogui()
    if _PYPERCLIP:
        pyperclip.copy(text)
        time.sleep(0.15)
        pyautogui.hotkey("ctrl", "v")
        time.sleep(0.1)
    else:
        pyautogui.write(text, interval=0.03)

def _open_telegram() -> bool:
    """Attempts to focus or launch the Telegram Desktop application."""
    _require_pyautogui()
    # 1. Try to focus an already open Telegram window using PowerShell
    script = f'(New-Object -ComObject WScript.Shell).AppActivate("Telegram")'
    try:
        subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", script], 
                       capture_output=True, timeout=5)
        time.sleep(0.5)
    except Exception:
        pass
    
    # 2. If focus failed or to be sure, try searching via Start menu
    pyautogui.press("win")
    time.sleep(0.5)
    _paste_text("Telegram")
    time.sleep(0.8)
    pyautogui.press("enter")
    time.sleep(2.5) # Wait for app to load/focus
    return True

def _find_contact(name: str) -> bool:
    """Uses Telegram's internal search to find and select a contact."""
    if not name:
        return False
    _require_pyautogui()
    # Focus global search (Ctrl+F or Ctrl+K in Telegram Desktop)
    pyautogui.hotkey("ctrl", "f")
    time.sleep(0.5)
    
    # Clear previous search content
    pyautogui.hotkey("ctrl", "a")
    pyautogui.press("delete")
    time.sleep(0.2)
    
    # Paste contact name and search
    _paste_text(name)
    time.sleep(1.2) # Wait for search results
    
    # Select the first result
    pyautogui.press("enter")
    time.sleep(0.5)
    return True

def telegram_advanced(parameters=None, player=None):
    """
    Controls advanced Telegram functionalities using desktop automation.
    Actions supported: open_chat, send_message, send_voice, send_video.
    """
    params = parameters or {}
    action = params.get("action", "").lower().strip()
    contact_name = params.get("contact_name", "").strip()
    message_text = params.get("message_text", "").strip()
    audio_path = params.get("audio_path", "").strip()
    video_path = params.get("video_path", "").strip()

    if not _PYAUTOGUI:
        return "Error: PyAutoGUI is not installed — cannot control the desktop."

    try:
        if player:
            player.write_log(f"[Telegram] Action: {action}")

        if action == 'open_chat':
            _open_telegram()
            if _find_contact(contact_name):
                return f"Opened chat for {contact_name} in Telegram."
            return f"Telegram opened, but could not confirm search for {contact_name}."

        elif action == 'send_message':
            if not message_text:
                return "Error: No message text provided."
            _open_telegram()
            if _find_contact(contact_name):
                _paste_text(message_text)
                time.sleep(0.2)
                pyautogui.press("enter")
                return f"Sent message to {contact_name}: '{message_text[:50]}...'"
            return f"Failed to find contact '{contact_name}' in Telegram."

        elif action in ('send_voice', 'send_video'):
            file_path = audio_path if action == 'send_voice' else video_path
            if not file_path:
                return f"Error: No file path provided for {action}."
            
            p = Path(file_path).resolve()
            if not p.exists():
                return f"Error: File does not exist at {file_path}"
            
            _open_telegram()
            if _find_contact(contact_name):
                # Ctrl+O is the standard shortcut for "Open file" in Telegram Desktop
                pyautogui.hotkey("ctrl", "o")
                time.sleep(1.0)
                
                # Paste the absolute path into the file dialog
                _paste_text(str(p))
                time.sleep(0.5)
                pyautogui.press("enter")
                time.sleep(1.5)
                
                # Telegram usually shows a confirmation/caption dialog for files
                # We press Enter again to confirm the upload
                pyautogui.press("enter")
                return f"Successfully uploaded {p.name} to {contact_name}."
            return f"Failed to find contact '{contact_name}' to send file."

        else:
            return f"Unknown action: '{action}'. Available: open_chat, send_message, send_voice, send_video."

    except Exception as e:
        error_msg = f"Telegram automation failed: {str(e)}"
        if player:
            player.write_log(f"[Telegram] ERR: {error_msg}")
        return error_msg
