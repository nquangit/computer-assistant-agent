"""
Window Manager Tools
List, focus, close, minimize, and maximize windows.
"""

import subprocess


def list_windows() -> dict:
    """List all visible windows.

    Returns:
        dict: List of window titles
    """
    try:
        try:
            import win32gui
            import win32process

            windows = []

            def enum_windows_callback(hwnd, results):
                if win32gui.IsWindowVisible(hwnd) and win32gui.GetWindowText(hwnd):
                    title = win32gui.GetWindowText(hwnd)
                    if title and len(title.strip()) > 0:
                        results.append({"title": title, "hwnd": hwnd})

            win32gui.EnumWindows(enum_windows_callback, windows)
            
            # Return just the titles for cleaner output
            window_titles = [w["title"] for w in windows if w["title"].strip()]
            return {"result": window_titles}

        except ImportError:
            # Fallback using PowerShell
            result = subprocess.run(
                [
                    "powershell",
                    "-Command",
                    "Get-Process | Where-Object {$_.MainWindowTitle} | Select-Object -ExpandProperty MainWindowTitle",
                ],
                capture_output=True,
                text=True,
            )
            windows = [w.strip() for w in result.stdout.strip().split("\n") if w.strip()]
            return {"result": windows}

    except Exception as e:
        return {"result": f"Error listing windows: {str(e)}"}


def focus_window(title: str) -> dict:
    """Bring a window to the foreground.

    Args:
        title: Window title (partial match supported)

    Returns:
        dict: Result of the operation
    """
    try:
        try:
            import win32gui
            import win32con

            target_hwnd = None

            def enum_windows_callback(hwnd, results):
                nonlocal target_hwnd
                if win32gui.IsWindowVisible(hwnd):
                    window_title = win32gui.GetWindowText(hwnd)
                    if title.lower() in window_title.lower():
                        target_hwnd = hwnd
                        return False  # Stop enumeration
                return True

            win32gui.EnumWindows(enum_windows_callback, None)

            if target_hwnd:
                # Restore if minimized
                if win32gui.IsIconic(target_hwnd):
                    win32gui.ShowWindow(target_hwnd, win32con.SW_RESTORE)
                # Bring to foreground
                win32gui.SetForegroundWindow(target_hwnd)
                actual_title = win32gui.GetWindowText(target_hwnd)
                return {"result": f"Focused window: {actual_title}"}
            else:
                return {"result": f"No window found matching: {title}"}

        except ImportError:
            # Fallback using PowerShell
            script = f'''
            Add-Type @"
            using System;
            using System.Runtime.InteropServices;
            public class Win32 {{
                [DllImport("user32.dll")]
                public static extern bool SetForegroundWindow(IntPtr hWnd);
            }}
"@
            $process = Get-Process | Where-Object {{$_.MainWindowTitle -like "*{title}*"}} | Select-Object -First 1
            if ($process) {{
                [Win32]::SetForegroundWindow($process.MainWindowHandle)
                Write-Output "Focused: $($process.MainWindowTitle)"
            }} else {{
                Write-Output "Window not found"
            }}
            '''
            result = subprocess.run(["powershell", "-Command", script], capture_output=True, text=True)
            return {"result": result.stdout.strip()}

    except Exception as e:
        return {"result": f"Error focusing window: {str(e)}"}


def close_window(title: str) -> dict:
    """Close a window by title.

    Args:
        title: Window title (partial match supported)

    Returns:
        dict: Result of the operation
    """
    try:
        try:
            import win32gui
            import win32con

            target_hwnd = None
            target_title = None

            def enum_windows_callback(hwnd, results):
                nonlocal target_hwnd, target_title
                if win32gui.IsWindowVisible(hwnd):
                    window_title = win32gui.GetWindowText(hwnd)
                    if title.lower() in window_title.lower():
                        target_hwnd = hwnd
                        target_title = window_title
                        return False
                return True

            win32gui.EnumWindows(enum_windows_callback, None)

            if target_hwnd:
                win32gui.PostMessage(target_hwnd, win32con.WM_CLOSE, 0, 0)
                return {"result": f"Closed window: {target_title}"}
            else:
                return {"result": f"No window found matching: {title}"}

        except ImportError:
            # Fallback: Use taskkill for the process
            result = subprocess.run(
                ["powershell", "-Command", f"Get-Process | Where-Object {{$_.MainWindowTitle -like '*{title}*'}} | Stop-Process -Force"],
                capture_output=True,
                text=True,
            )
            return {"result": f"Attempted to close windows matching: {title}"}

    except Exception as e:
        return {"result": f"Error closing window: {str(e)}"}


def minimize_window(title: str = None) -> dict:
    """Minimize a window or all windows.

    Args:
        title: Window title to minimize. If None, minimizes the active window.

    Returns:
        dict: Result of the operation
    """
    try:
        try:
            import win32gui
            import win32con

            if title:
                target_hwnd = None

                def enum_windows_callback(hwnd, results):
                    nonlocal target_hwnd
                    if win32gui.IsWindowVisible(hwnd):
                        window_title = win32gui.GetWindowText(hwnd)
                        if title.lower() in window_title.lower():
                            target_hwnd = hwnd
                            return False
                    return True

                win32gui.EnumWindows(enum_windows_callback, None)

                if target_hwnd:
                    win32gui.ShowWindow(target_hwnd, win32con.SW_MINIMIZE)
                    actual_title = win32gui.GetWindowText(target_hwnd)
                    return {"result": f"Minimized window: {actual_title}"}
                else:
                    return {"result": f"No window found matching: {title}"}
            else:
                # Minimize active window
                hwnd = win32gui.GetForegroundWindow()
                win32gui.ShowWindow(hwnd, win32con.SW_MINIMIZE)
                return {"result": "Minimized active window"}

        except ImportError:
            # Fallback using keyboard shortcut
            import ctypes
            VK_LWIN = 0x5B
            VK_DOWN = 0x28
            
            ctypes.windll.user32.keybd_event(VK_LWIN, 0, 0, 0)
            ctypes.windll.user32.keybd_event(VK_DOWN, 0, 0, 0)
            ctypes.windll.user32.keybd_event(VK_DOWN, 0, 2, 0)
            ctypes.windll.user32.keybd_event(VK_LWIN, 0, 2, 0)
            return {"result": "Minimized active window"}

    except Exception as e:
        return {"result": f"Error minimizing window: {str(e)}"}


def maximize_window(title: str = None) -> dict:
    """Maximize a window.

    Args:
        title: Window title to maximize. If None, maximizes the active window.

    Returns:
        dict: Result of the operation
    """
    try:
        try:
            import win32gui
            import win32con

            if title:
                target_hwnd = None

                def enum_windows_callback(hwnd, results):
                    nonlocal target_hwnd
                    if win32gui.IsWindowVisible(hwnd):
                        window_title = win32gui.GetWindowText(hwnd)
                        if title.lower() in window_title.lower():
                            target_hwnd = hwnd
                            return False
                    return True

                win32gui.EnumWindows(enum_windows_callback, None)

                if target_hwnd:
                    win32gui.ShowWindow(target_hwnd, win32con.SW_MAXIMIZE)
                    actual_title = win32gui.GetWindowText(target_hwnd)
                    return {"result": f"Maximized window: {actual_title}"}
                else:
                    return {"result": f"No window found matching: {title}"}
            else:
                # Maximize active window
                hwnd = win32gui.GetForegroundWindow()
                win32gui.ShowWindow(hwnd, win32con.SW_MAXIMIZE)
                return {"result": "Maximized active window"}

        except ImportError:
            # Fallback using keyboard shortcut
            import ctypes
            VK_LWIN = 0x5B
            VK_UP = 0x26
            
            ctypes.windll.user32.keybd_event(VK_LWIN, 0, 0, 0)
            ctypes.windll.user32.keybd_event(VK_UP, 0, 0, 0)
            ctypes.windll.user32.keybd_event(VK_UP, 0, 2, 0)
            ctypes.windll.user32.keybd_event(VK_LWIN, 0, 2, 0)
            return {"result": "Maximized active window"}

    except Exception as e:
        return {"result": f"Error maximizing window: {str(e)}"}


# Tool declarations for Gemini
WINDOW_TOOL_DECLARATIONS = [
    {
        "name": "list_windows",
        "description": "List all currently open and visible windows on the desktop.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "focus_window",
        "description": "Bring a specific window to the foreground and focus it. Uses partial title matching.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "title": {
                    "type": "STRING",
                    "description": "Title or partial title of the window to focus",
                },
            },
            "required": ["title"],
        },
    },
    {
        "name": "close_window",
        "description": "Close a window by its title. Uses partial title matching.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "title": {
                    "type": "STRING",
                    "description": "Title or partial title of the window to close",
                },
            },
            "required": ["title"],
        },
    },
    {
        "name": "minimize_window",
        "description": "Minimize a window. If no title provided, minimizes the active window.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "title": {
                    "type": "STRING",
                    "description": "Optional: Title or partial title of the window to minimize",
                },
            },
            "required": [],
        },
    },
    {
        "name": "maximize_window",
        "description": "Maximize a window. If no title provided, maximizes the active window.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "title": {
                    "type": "STRING",
                    "description": "Optional: Title or partial title of the window to maximize",
                },
            },
            "required": [],
        },
    },
]
