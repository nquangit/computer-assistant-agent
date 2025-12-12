"""
Application Launcher Tool
Launch Windows applications by name or path.
"""

import os
import subprocess


def launch_application(application: str, arguments: str = None) -> dict:
    """Launch any Windows application by name or path.

    Args:
        application: Application name (e.g., 'word', 'firefox', 'notepad', 'explorer') or full path to executable
        arguments: Optional arguments or path to pass to the application

    Returns:
        dict: Result of the operation
    """
    try:
        # Common application paths for third-party apps
        app_paths = {
            "firefox": [
                r"C:\Program Files\Mozilla Firefox\firefox.exe",
                r"C:\Program Files (x86)\Mozilla Firefox\firefox.exe",
            ],
            "chrome": [
                r"C:\Program Files\Google\Chrome\Application\chrome.exe",
                r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
            ],
            "vscode": [
                r"C:\Program Files\Microsoft VS Code\Code.exe",
                r"C:\Users\{}\AppData\Local\Programs\Microsoft VS Code\Code.exe".format(
                    os.environ.get("USERNAME", "")
                ),
            ],
            "notepad++": [
                r"C:\Program Files\Notepad++\notepad++.exe",
                r"C:\Program Files (x86)\Notepad++\notepad++.exe",
            ],
            "cursor": [
                r"C:\Users\{}\AppData\Local\Programs\cursor\Cursor.exe".format(
                    os.environ.get("USERNAME", "")
                ),
            ],
            "spotify": [
                r"C:\Users\{}\AppData\Roaming\Spotify\Spotify.exe".format(
                    os.environ.get("USERNAME", "")
                ),
            ],
            "discord": [
                r"C:\Users\{}\AppData\Local\Discord\Update.exe".format(
                    os.environ.get("USERNAME", "")
                ),
            ],
            "slack": [
                r"C:\Users\{}\AppData\Local\slack\slack.exe".format(
                    os.environ.get("USERNAME", "")
                ),
            ],
            "telegram": [
                r"C:\Users\{}\AppData\Roaming\Telegram Desktop\Telegram.exe".format(
                    os.environ.get("USERNAME", "")
                ),
            ],
        }

        # Built-in Windows applications (in PATH)
        builtin_apps = {
            "word": "winword",
            "excel": "excel",
            "powerpoint": "powerpnt",
            "outlook": "outlook",
            "notepad": "notepad",
            "edge": "msedge",
            "explorer": "explorer",
            "file explorer": "explorer",
            "calculator": "calc",
            "paint": "mspaint",
            "cmd": "cmd",
            "command prompt": "cmd",
            "powershell": "powershell",
            "terminal": "wt",
            "windows terminal": "wt",
            "task manager": "taskmgr",
            "control panel": "control",
            "settings": "ms-settings:",
            "snipping tool": "snippingtool",
            "screen snip": "ms-screenclip:",
            "magnifier": "magnify",
            "on-screen keyboard": "osk",
            "character map": "charmap",
            "device manager": "devmgmt.msc",
            "disk management": "diskmgmt.msc",
            "event viewer": "eventvwr.msc",
            "services": "services.msc",
            "registry editor": "regedit",
            "system configuration": "msconfig",
            "resource monitor": "resmon",
            "performance monitor": "perfmon",
            "computer management": "compmgmt.msc",
        }

        # Normalize application name
        app_lower = application.lower()

        # Check if it's a full path
        if os.path.isfile(application):
            app_to_launch = application
        # Check if it's in our path mappings
        elif app_lower in app_paths:
            # Find the first existing path
            app_to_launch = None
            for path in app_paths[app_lower]:
                if os.path.isfile(path):
                    app_to_launch = path
                    break
            if not app_to_launch:
                return {
                    "result": f"Error: {application} not found in common installation locations"
                }
        # Check if it's a built-in app
        elif app_lower in builtin_apps:
            app_to_launch = builtin_apps[app_lower]
        else:
            # Try as-is (might be in PATH or user provided exact name)
            app_to_launch = application

        # Handle special URI-based apps (like ms-settings:)
        if app_to_launch.endswith(":"):
            subprocess.Popen(["start", "", app_to_launch], shell=True)
            return {"result": f"Launched {application}"}

        # Build and execute command
        if arguments:
            subprocess.Popen([app_to_launch, arguments])
            return {"result": f"Launched {application} with arguments: {arguments}"}
        else:
            subprocess.Popen([app_to_launch])
            return {"result": f"Launched {application}"}
    except Exception as e:
        return {"result": f"Error launching {application}: {str(e)}"}


# Tool declaration for Gemini
APPLICATION_TOOL_DECLARATION = {
    "name": "launch_application",
    "description": "Launch any Windows application by name or path. Supports common applications like Word, Excel, Firefox, Chrome, VS Code, Notepad, File Explorer, Calculator, Paint, Settings, Task Manager, and many more. Can also accept full paths to executables.",
    "parameters": {
        "type": "OBJECT",
        "properties": {
            "application": {
                "type": "STRING",
                "description": "Name of the application to launch (e.g., 'word', 'firefox', 'notepad', 'explorer', 'chrome', 'calculator', 'settings', 'terminal') or full path to an executable file.",
            },
            "arguments": {
                "type": "STRING",
                "description": "Optional arguments to pass to the application. For File Explorer, this can be a path (e.g., 'C:\\Users'). For other applications, this can be a file to open or command-line arguments.",
            },
        },
        "required": ["application"],
    },
}
