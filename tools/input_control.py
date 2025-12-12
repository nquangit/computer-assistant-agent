"""
Input Control Tools
Voice-friendly keyboard shortcuts only (removed mouse control and long text typing).
"""


def press_hotkey(keys: str) -> dict:
    """Press a keyboard shortcut or key combination.

    Args:
        keys: Key combination (e.g., 'ctrl+c', 'ctrl+shift+s', 'alt+tab', 'win+d', 'enter', 'escape')

    Returns:
        dict: Result of the operation
    """
    try:
        try:
            from pynput.keyboard import Controller, Key

            keyboard = Controller()

            # Map common key names to pynput keys
            key_map = {
                "ctrl": Key.ctrl,
                "control": Key.ctrl,
                "alt": Key.alt,
                "shift": Key.shift,
                "win": Key.cmd,
                "windows": Key.cmd,
                "cmd": Key.cmd,
                "enter": Key.enter,
                "return": Key.enter,
                "escape": Key.esc,
                "esc": Key.esc,
                "tab": Key.tab,
                "space": Key.space,
                "backspace": Key.backspace,
                "delete": Key.delete,
                "del": Key.delete,
                "up": Key.up,
                "down": Key.down,
                "left": Key.left,
                "right": Key.right,
                "home": Key.home,
                "end": Key.end,
                "pageup": Key.page_up,
                "pagedown": Key.page_down,
                "f1": Key.f1,
                "f2": Key.f2,
                "f3": Key.f3,
                "f4": Key.f4,
                "f5": Key.f5,
                "f6": Key.f6,
                "f7": Key.f7,
                "f8": Key.f8,
                "f9": Key.f9,
                "f10": Key.f10,
                "f11": Key.f11,
                "f12": Key.f12,
                "printscreen": Key.print_screen,
                "prtsc": Key.print_screen,
                "insert": Key.insert,
                "capslock": Key.caps_lock,
                "numlock": Key.num_lock,
            }

            # Parse key combination
            key_parts = [k.strip().lower() for k in keys.split("+")]
            
            # Separate modifiers and regular keys
            modifiers = []
            regular_keys = []
            
            for part in key_parts:
                if part in key_map:
                    key = key_map[part]
                    if part in ["ctrl", "control", "alt", "shift", "win", "windows", "cmd"]:
                        modifiers.append(key)
                    else:
                        regular_keys.append(key)
                elif len(part) == 1:
                    regular_keys.append(part)
                else:
                    return {"result": f"Unknown key: {part}"}

            # Press modifiers
            for mod in modifiers:
                keyboard.press(mod)
            
            # Press and release regular keys
            for key in regular_keys:
                keyboard.press(key)
                keyboard.release(key)
            
            # Release modifiers in reverse order
            for mod in reversed(modifiers):
                keyboard.release(mod)

            return {"result": f"Pressed: {keys}"}

        except ImportError:
            # Fallback using ctypes for common shortcuts
            import ctypes

            # Virtual key codes
            VK_MAP = {
                "ctrl": 0x11,
                "control": 0x11,
                "alt": 0x12,
                "shift": 0x10,
                "win": 0x5B,
                "windows": 0x5B,
                "enter": 0x0D,
                "escape": 0x1B,
                "esc": 0x1B,
                "tab": 0x09,
                "space": 0x20,
                "backspace": 0x08,
                "delete": 0x2E,
                "up": 0x26,
                "down": 0x28,
                "left": 0x25,
                "right": 0x27,
                "f1": 0x70, "f2": 0x71, "f3": 0x72, "f4": 0x73,
                "f5": 0x74, "f6": 0x75, "f7": 0x76, "f8": 0x77,
                "f9": 0x78, "f10": 0x79, "f11": 0x7A, "f12": 0x7B,
            }
            
            # Add letter/number keys
            for c in "abcdefghijklmnopqrstuvwxyz":
                VK_MAP[c] = ord(c.upper())
            for c in "0123456789":
                VK_MAP[c] = ord(c)

            key_parts = [k.strip().lower() for k in keys.split("+")]
            
            # Press all keys
            for part in key_parts:
                if part in VK_MAP:
                    ctypes.windll.user32.keybd_event(VK_MAP[part], 0, 0, 0)
            
            # Release all keys in reverse
            for part in reversed(key_parts):
                if part in VK_MAP:
                    ctypes.windll.user32.keybd_event(VK_MAP[part], 0, 2, 0)

            return {"result": f"Pressed: {keys}"}

    except Exception as e:
        return {"result": f"Error pressing hotkey: {str(e)}"}


def type_text(text: str) -> dict:
    """Type text at the current cursor position.

    Args:
        text: Text to type (works best with short phrases)

    Returns:
        dict: Result of the operation
    """
    try:
        try:
            from pynput.keyboard import Controller
            import time

            keyboard = Controller()
            
            # Type with small delay between characters to prevent issues
            for char in text:
                keyboard.type(char)
                time.sleep(0.02)  # 20ms delay between keystrokes

            preview = text[:50] + "..." if len(text) > 50 else text
            return {"result": f"Typed: {preview}"}

        except ImportError:
            # Fallback using pyperclip + paste
            try:
                import pyperclip
                
                # Save current clipboard
                old_clipboard = pyperclip.paste()
                
                # Copy text to clipboard and paste
                pyperclip.copy(text)
                press_hotkey("ctrl+v")
                
                # Restore old clipboard
                pyperclip.copy(old_clipboard)
                
                preview = text[:50] + "..." if len(text) > 50 else text
                return {"result": f"Typed: {preview}"}
            except ImportError:
                return {"result": "Error: pynput or pyperclip library required"}

    except Exception as e:
        return {"result": f"Error typing text: {str(e)}"}


def undo() -> dict:
    """Undo the last action (Ctrl+Z).

    Returns:
        dict: Result of the operation
    """
    return press_hotkey("ctrl+z")


def redo() -> dict:
    """Redo the last undone action (Ctrl+Y).

    Returns:
        dict: Result of the operation
    """
    return press_hotkey("ctrl+y")


def copy() -> dict:
    """Copy selected content (Ctrl+C).

    Returns:
        dict: Result of the operation
    """
    return press_hotkey("ctrl+c")


def paste() -> dict:
    """Paste clipboard content (Ctrl+V).

    Returns:
        dict: Result of the operation
    """
    return press_hotkey("ctrl+v")


def cut() -> dict:
    """Cut selected content (Ctrl+X).

    Returns:
        dict: Result of the operation
    """
    return press_hotkey("ctrl+x")


def select_all() -> dict:
    """Select all content (Ctrl+A).

    Returns:
        dict: Result of the operation
    """
    return press_hotkey("ctrl+a")


def save() -> dict:
    """Save current document (Ctrl+S).

    Returns:
        dict: Result of the operation
    """
    return press_hotkey("ctrl+s")


def find() -> dict:
    """Open find dialog (Ctrl+F).

    Returns:
        dict: Result of the operation
    """
    return press_hotkey("ctrl+f")


def new_tab() -> dict:
    """Open new tab in browser/application (Ctrl+T).

    Returns:
        dict: Result of the operation
    """
    return press_hotkey("ctrl+t")


def close_tab() -> dict:
    """Close current tab (Ctrl+W).

    Returns:
        dict: Result of the operation
    """
    return press_hotkey("ctrl+w")


def refresh() -> dict:
    """Refresh current page/view (F5).

    Returns:
        dict: Result of the operation
    """
    return press_hotkey("f5")


def fullscreen() -> dict:
    """Toggle fullscreen mode (F11).

    Returns:
        dict: Result of the operation
    """
    return press_hotkey("f11")


def close_window() -> dict:
    """Close current window (Alt+F4).

    Returns:
        dict: Result of the operation
    """
    return press_hotkey("alt+f4")


def zoom_in() -> dict:
    """Zoom in (Ctrl+Plus).

    Returns:
        dict: Result of the operation
    """
    return press_hotkey("ctrl+=")


def zoom_out() -> dict:
    """Zoom out (Ctrl+Minus).

    Returns:
        dict: Result of the operation
    """
    return press_hotkey("ctrl+-")


def zoom_reset() -> dict:
    """Reset zoom to 100% (Ctrl+0).

    Returns:
        dict: Result of the operation
    """
    return press_hotkey("ctrl+0")


# Tool declarations for Gemini
INPUT_TOOL_DECLARATIONS = [
    {
        "name": "type_text",
        "description": "Type text at the current cursor position. Useful for typing short phrases, names, emails, URLs, or any text you dictate.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "text": {
                    "type": "STRING",
                    "description": "The text to type",
                },
            },
            "required": ["text"],
        },
    },
    {
        "name": "press_hotkey",
        "description": "Press a keyboard shortcut. Examples: 'ctrl+c' (copy), 'ctrl+v' (paste), 'ctrl+z' (undo), 'alt+f4' (close), 'ctrl+s' (save), 'f5' (refresh).",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "keys": {
                    "type": "STRING",
                    "description": "Key combination with + separator (e.g., 'ctrl+c', 'alt+f4', 'ctrl+shift+s')",
                },
            },
            "required": ["keys"],
        },
    },
    {
        "name": "undo",
        "description": "Undo the last action. Same as Ctrl+Z.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "redo",
        "description": "Redo the last undone action. Same as Ctrl+Y.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "copy",
        "description": "Copy selected content to clipboard. Same as Ctrl+C.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "paste",
        "description": "Paste content from clipboard. Same as Ctrl+V.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "cut",
        "description": "Cut selected content. Same as Ctrl+X.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "select_all",
        "description": "Select all content. Same as Ctrl+A.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "save",
        "description": "Save the current document. Same as Ctrl+S.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "find",
        "description": "Open find/search dialog. Same as Ctrl+F.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "new_tab",
        "description": "Open a new tab in browser or application. Same as Ctrl+T.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "close_tab",
        "description": "Close the current tab. Same as Ctrl+W.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "refresh",
        "description": "Refresh the current page or view. Same as F5.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "fullscreen",
        "description": "Toggle fullscreen mode. Same as F11.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "zoom_in",
        "description": "Zoom in on the current view.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "zoom_out",
        "description": "Zoom out on the current view.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "zoom_reset",
        "description": "Reset zoom to 100%.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
]
