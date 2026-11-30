import os
import platform
import subprocess

def system_status() -> dict:
    return {
        "platform": platform.platform(),
        "python": platform.python_version(),
        "computer": platform.node(),
        "safe_actions": ["open_notepad", "open_calculator", "open_explorer"],
    }

def run_safe_action(action: str) -> str:
    # Deliberately allowlisted. Never pass user text to a shell.
    if platform.system() != "Windows":
        return "These desktop actions are currently configured for Windows only."
    commands = {
        "open_notepad": ["notepad.exe"],
        "open_calculator": ["calc.exe"],
        "open_explorer": ["explorer.exe"],
    }
    if action not in commands:
        return "That action is not enabled. Available actions: open_notepad, open_calculator, open_explorer."
    try:
        subprocess.Popen(commands[action], shell=False)
        return f"Started {action.replace('_', ' ')}."
    except Exception as exc:
        return f"Could not start the application: {exc}"
