import os
import sys
from actions.auto_startup_shortcut import auto_startup_shortcut

def configure_auto_startup(parameters=None, player=None):
    """
    Configures the assistant to start automatically when the computer boots up.
    Delegates to the auto_startup_shortcut implementation for Windows.
    """
    # Currently specifically optimized for Windows.
    if os.name == 'nt':
        return auto_startup_shortcut(parameters=parameters, player=player)
    else:
        return "Auto-startup configuration is currently only supported on Windows."
