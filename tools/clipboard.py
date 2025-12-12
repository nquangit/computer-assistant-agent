"""
Clipboard Tools
Copy, paste, and manage clipboard content.
"""


def copy_to_clipboard(text: str) -> dict:
    """Copy text to the clipboard.

    Args:
        text: Text to copy to clipboard

    Returns:
        dict: Result of the operation
    """
    try:
        try:
            import pyperclip

            pyperclip.copy(text)
            preview = text[:50] + "..." if len(text) > 50 else text
            return {"result": f"Copied to clipboard: {preview}"}

        except ImportError:
            # Fallback using PowerShell
            import subprocess

            # Escape special characters for PowerShell
            escaped_text = text.replace("'", "''")
            subprocess.run(
                ["powershell", "-Command", f"Set-Clipboard -Value '{escaped_text}'"],
                check=True,
            )
            preview = text[:50] + "..." if len(text) > 50 else text
            return {"result": f"Copied to clipboard: {preview}"}

    except Exception as e:
        return {"result": f"Error copying to clipboard: {str(e)}"}


def get_clipboard() -> dict:
    """Get the current clipboard content.

    Returns:
        dict: Clipboard content
    """
    try:
        try:
            import pyperclip

            content = pyperclip.paste()
            return {"result": content if content else "(clipboard is empty)"}

        except ImportError:
            # Fallback using PowerShell
            import subprocess

            result = subprocess.run(
                ["powershell", "-Command", "Get-Clipboard"],
                capture_output=True,
                text=True,
            )
            content = result.stdout.strip()
            return {"result": content if content else "(clipboard is empty)"}

    except Exception as e:
        return {"result": f"Error reading clipboard: {str(e)}"}


def clear_clipboard() -> dict:
    """Clear the clipboard content.

    Returns:
        dict: Result of the operation
    """
    try:
        try:
            import pyperclip

            pyperclip.copy("")
            return {"result": "Clipboard cleared"}

        except ImportError:
            # Fallback using PowerShell
            import subprocess

            subprocess.run(
                ["powershell", "-Command", "Set-Clipboard -Value $null"],
                check=True,
            )
            return {"result": "Clipboard cleared"}

    except Exception as e:
        return {"result": f"Error clearing clipboard: {str(e)}"}


# Tool declarations for Gemini
CLIPBOARD_TOOL_DECLARATIONS = [
    {
        "name": "copy_to_clipboard",
        "description": "Copy text to the system clipboard.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "text": {
                    "type": "STRING",
                    "description": "Text to copy to the clipboard",
                },
            },
            "required": ["text"],
        },
    },
    {
        "name": "get_clipboard",
        "description": "Get the current content of the system clipboard.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "clear_clipboard",
        "description": "Clear the system clipboard content.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
]
