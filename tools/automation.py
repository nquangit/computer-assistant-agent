"""
Automation Tools
Voice-friendly system automation (no command-line tools).
"""

import os
import subprocess
import ctypes


def empty_recycle_bin() -> dict:
    """Empty the Windows Recycle Bin.

    Returns:
        dict: Result of the operation
    """
    try:
        # SHEmptyRecycleBin flags
        SHERB_NOCONFIRMATION = 0x00000001
        SHERB_NOPROGRESSUI = 0x00000002
        SHERB_NOSOUND = 0x00000004

        shell32 = ctypes.windll.shell32
        result = shell32.SHEmptyRecycleBinW(
            None, None,
            SHERB_NOCONFIRMATION | SHERB_NOPROGRESSUI | SHERB_NOSOUND
        )

        if result == 0:
            return {"result": "Recycle Bin emptied"}
        else:
            return {"result": "Recycle Bin is already empty"}

    except Exception as e:
        return {"result": f"Error emptying Recycle Bin: {str(e)}"}


def toggle_wifi(enable: bool = None) -> dict:
    """Toggle Wi-Fi on or off.

    Args:
        enable: True to enable, False to disable, None to toggle

    Returns:
        dict: Result of the operation
    """
    try:
        # Get current state if toggling
        if enable is None:
            result = subprocess.run(
                ["netsh", "interface", "show", "interface"],
                capture_output=True,
                text=True,
            )
            # Check if Wi-Fi is enabled
            if "Wi-Fi" in result.stdout:
                for line in result.stdout.split("\n"):
                    if "Wi-Fi" in line:
                        enable = "Disabled" in line
                        break

        if enable:
            subprocess.run(
                ["netsh", "interface", "set", "interface", "Wi-Fi", "enabled"],
                capture_output=True,
                check=True,
            )
            return {"result": "Wi-Fi enabled"}
        else:
            subprocess.run(
                ["netsh", "interface", "set", "interface", "Wi-Fi", "disabled"],
                capture_output=True,
                check=True,
            )
            return {"result": "Wi-Fi disabled"}

    except subprocess.CalledProcessError:
        return {"result": "Error: Could not toggle Wi-Fi. May require administrator privileges."}
    except Exception as e:
        return {"result": f"Error toggling Wi-Fi: {str(e)}"}


def toggle_bluetooth(enable: bool = None) -> dict:
    """Toggle Bluetooth on or off.

    Args:
        enable: True to enable, False to disable, None to toggle

    Returns:
        dict: Result of the operation
    """
    try:
        # Use PowerShell to toggle Bluetooth via Windows Settings
        if enable is None:
            # Toggle - check current state first
            check_script = '''
            Add-Type -AssemblyName System.Runtime.WindowsRuntime
            $asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object { $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' })[0]
            Function Await($WinRtTask, $ResultType) {
                $asTask = $asTaskGeneric.MakeGenericMethod($ResultType)
                $netTask = $asTask.Invoke($null, @($WinRtTask))
                $netTask.Wait(-1) | Out-Null
                $netTask.Result
            }
            [Windows.Devices.Radios.Radio,Windows.System.Devices,ContentType=WindowsRuntime] | Out-Null
            [Windows.Devices.Radios.RadioState,Windows.System.Devices,ContentType=WindowsRuntime] | Out-Null
            $radios = Await ([Windows.Devices.Radios.Radio]::GetRadiosAsync()) ([System.Collections.Generic.IReadOnlyList[Windows.Devices.Radios.Radio]])
            $bluetooth = $radios | Where-Object { $_.Kind -eq 'Bluetooth' }
            if ($bluetooth.State -eq 'On') { Write-Output 'On' } else { Write-Output 'Off' }
            '''
            result = subprocess.run(
                ["powershell", "-Command", check_script],
                capture_output=True,
                text=True,
            )
            enable = "Off" in result.stdout

        state = "On" if enable else "Off"
        toggle_script = f'''
        Add-Type -AssemblyName System.Runtime.WindowsRuntime
        $asTaskGeneric = ([System.WindowsRuntimeSystemExtensions].GetMethods() | Where-Object {{ $_.Name -eq 'AsTask' -and $_.GetParameters().Count -eq 1 -and $_.GetParameters()[0].ParameterType.Name -eq 'IAsyncOperation`1' }})[0]
        Function Await($WinRtTask, $ResultType) {{
            $asTask = $asTaskGeneric.MakeGenericMethod($ResultType)
            $netTask = $asTask.Invoke($null, @($WinRtTask))
            $netTask.Wait(-1) | Out-Null
            $netTask.Result
        }}
        [Windows.Devices.Radios.Radio,Windows.System.Devices,ContentType=WindowsRuntime] | Out-Null
        [Windows.Devices.Radios.RadioState,Windows.System.Devices,ContentType=WindowsRuntime] | Out-Null
        $radios = Await ([Windows.Devices.Radios.Radio]::GetRadiosAsync()) ([System.Collections.Generic.IReadOnlyList[Windows.Devices.Radios.Radio]])
        $bluetooth = $radios | Where-Object {{ $_.Kind -eq 'Bluetooth' }}
        Await ($bluetooth.SetStateAsync("{state}")) ([Windows.Devices.Radios.RadioAccessStatus])
        '''
        subprocess.run(["powershell", "-Command", toggle_script], capture_output=True)
        
        return {"result": f"Bluetooth {'enabled' if enable else 'disabled'}"}

    except Exception as e:
        return {"result": f"Error toggling Bluetooth: {str(e)}"}


def toggle_night_light(enable: bool = None) -> dict:
    """Toggle night light (blue light filter).

    Args:
        enable: True to enable, False to disable, None to toggle

    Returns:
        dict: Result of the operation
    """
    try:
        # Night Light is controlled via registry
        import winreg

        key_path = r"Software\Microsoft\Windows\CurrentVersion\CloudStore\Store\DefaultAccount\Current\default$windows.data.bluelightreduction.bluelightreductionstate\windows.data.bluelightreduction.bluelightreductionstate"
        
        # Simpler approach: use ms-settings URI to open night light settings
        # For direct toggle, we can use the Action Center
        
        # Press Win+A to open Action Center, then we'd need to click Night Light
        # Instead, let's just open the settings page for now
        subprocess.Popen(["start", "", "ms-settings:nightlight"], shell=True)
        return {"result": "Opened Night Light settings. Please toggle manually."}

    except Exception as e:
        return {"result": f"Error with night light: {str(e)}"}


def toggle_dark_mode(enable: bool = None) -> dict:
    """Toggle Windows dark/light mode.

    Args:
        enable: True for dark mode, False for light mode, None to toggle

    Returns:
        dict: Result of the operation
    """
    try:
        import winreg

        key_path = r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize"
        
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_READ | winreg.KEY_WRITE) as key:
            # Get current state
            current_apps, _ = winreg.QueryValueEx(key, "AppsUseLightTheme")
            
            if enable is None:
                # Toggle
                new_value = 0 if current_apps == 1 else 1
            else:
                new_value = 0 if enable else 1  # 0 = dark, 1 = light
            
            # Set both app and system theme
            winreg.SetValueEx(key, "AppsUseLightTheme", 0, winreg.REG_DWORD, new_value)
            winreg.SetValueEx(key, "SystemUsesLightTheme", 0, winreg.REG_DWORD, new_value)
            
            mode = "Dark" if new_value == 0 else "Light"
            return {"result": f"Switched to {mode} mode"}

    except Exception as e:
        return {"result": f"Error toggling dark mode: {str(e)}"}


def open_settings_page(page: str) -> dict:
    """Open a specific Windows Settings page.

    Args:
        page: Settings page name (wifi, bluetooth, display, sound, battery, storage, 
              apps, notifications, privacy, update, accounts, personalization)

    Returns:
        dict: Result of the operation
    """
    settings_map = {
        "wifi": "ms-settings:network-wifi",
        "network": "ms-settings:network-wifi",
        "bluetooth": "ms-settings:bluetooth",
        "display": "ms-settings:display",
        "sound": "ms-settings:sound",
        "audio": "ms-settings:sound",
        "volume": "ms-settings:sound",
        "battery": "ms-settings:batterysaver",
        "power": "ms-settings:powersleep",
        "storage": "ms-settings:storagesense",
        "apps": "ms-settings:appsfeatures",
        "notifications": "ms-settings:notifications",
        "privacy": "ms-settings:privacy",
        "update": "ms-settings:windowsupdate",
        "accounts": "ms-settings:accounts",
        "personalization": "ms-settings:personalization",
        "background": "ms-settings:personalization-background",
        "colors": "ms-settings:personalization-colors",
        "lockscreen": "ms-settings:lockscreen",
        "keyboard": "ms-settings:keyboard",
        "mouse": "ms-settings:mousetouchpad",
        "time": "ms-settings:dateandtime",
        "language": "ms-settings:regionlanguage",
        "system": "ms-settings:",
    }

    try:
        page_lower = page.lower().strip()
        uri = settings_map.get(page_lower, f"ms-settings:{page_lower}")
        
        subprocess.Popen(["start", "", uri], shell=True)
        return {"result": f"Opened {page} settings"}

    except Exception as e:
        return {"result": f"Error opening settings: {str(e)}"}


def get_current_time() -> dict:
    """Get the current date and time.

    Returns:
        dict: Current date and time information
    """
    from datetime import datetime

    now = datetime.now()
    
    return {
        "result": {
            "time": now.strftime("%I:%M %p"),
            "date": now.strftime("%A, %B %d, %Y"),
            "full": now.strftime("%A, %B %d, %Y at %I:%M %p"),
        }
    }


def show_desktop() -> dict:
    """Show the desktop (minimize all windows).

    Returns:
        dict: Result of the operation
    """
    try:
        # Press Win+D
        VK_LWIN = 0x5B
        VK_D = 0x44

        ctypes.windll.user32.keybd_event(VK_LWIN, 0, 0, 0)
        ctypes.windll.user32.keybd_event(VK_D, 0, 0, 0)
        ctypes.windll.user32.keybd_event(VK_D, 0, 2, 0)
        ctypes.windll.user32.keybd_event(VK_LWIN, 0, 2, 0)

        return {"result": "Showing desktop"}

    except Exception as e:
        return {"result": f"Error: {str(e)}"}


def switch_window() -> dict:
    """Switch to the next window (Alt+Tab).

    Returns:
        dict: Result of the operation
    """
    try:
        VK_ALT = 0x12
        VK_TAB = 0x09

        ctypes.windll.user32.keybd_event(VK_ALT, 0, 0, 0)
        ctypes.windll.user32.keybd_event(VK_TAB, 0, 0, 0)
        ctypes.windll.user32.keybd_event(VK_TAB, 0, 2, 0)
        ctypes.windll.user32.keybd_event(VK_ALT, 0, 2, 0)

        return {"result": "Switched to next window"}

    except Exception as e:
        return {"result": f"Error: {str(e)}"}


def switch_virtual_desktop(direction: str) -> dict:
    """Switch between virtual desktops.

    Args:
        direction: 'next' or 'previous'

    Returns:
        dict: Result of the operation
    """
    try:
        VK_LWIN = 0x5B
        VK_CONTROL = 0x11
        VK_LEFT = 0x25
        VK_RIGHT = 0x27

        arrow = VK_RIGHT if direction.lower() in ["next", "right"] else VK_LEFT

        # Win+Ctrl+Left/Right
        ctypes.windll.user32.keybd_event(VK_LWIN, 0, 0, 0)
        ctypes.windll.user32.keybd_event(VK_CONTROL, 0, 0, 0)
        ctypes.windll.user32.keybd_event(arrow, 0, 0, 0)
        ctypes.windll.user32.keybd_event(arrow, 0, 2, 0)
        ctypes.windll.user32.keybd_event(VK_CONTROL, 0, 2, 0)
        ctypes.windll.user32.keybd_event(VK_LWIN, 0, 2, 0)

        return {"result": f"Switched to {direction} desktop"}

    except Exception as e:
        return {"result": f"Error: {str(e)}"}


def goto_desktop(number: int) -> dict:
    """Switch to a specific virtual desktop by number.

    Args:
        number: Desktop number (1-8)

    Returns:
        dict: Result of the operation
    """
    try:
        if number < 1 or number > 8:
            return {"result": "Error: Desktop number must be between 1 and 8"}

        VK_ALT = 0x12
        # Number keys 1-8 have virtual key codes 0x31-0x38
        VK_NUMBER = 0x30 + number

        # Press Alt+Number
        ctypes.windll.user32.keybd_event(VK_ALT, 0, 0, 0)
        ctypes.windll.user32.keybd_event(VK_NUMBER, 0, 0, 0)
        ctypes.windll.user32.keybd_event(VK_NUMBER, 0, 2, 0)
        ctypes.windll.user32.keybd_event(VK_ALT, 0, 2, 0)

        return {"result": f"Switched to desktop {number}"}

    except Exception as e:
        return {"result": f"Error: {str(e)}"}


def open_action_center() -> dict:
    """Open Windows Action Center / Quick Settings.

    Returns:
        dict: Result of the operation
    """
    try:
        # Win+A opens Action Center
        VK_LWIN = 0x5B
        VK_A = 0x41

        ctypes.windll.user32.keybd_event(VK_LWIN, 0, 0, 0)
        ctypes.windll.user32.keybd_event(VK_A, 0, 0, 0)
        ctypes.windll.user32.keybd_event(VK_A, 0, 2, 0)
        ctypes.windll.user32.keybd_event(VK_LWIN, 0, 2, 0)

        return {"result": "Opened Action Center"}

    except Exception as e:
        return {"result": f"Error: {str(e)}"}


def open_task_view() -> dict:
    """Open Task View to see all windows and virtual desktops.

    Returns:
        dict: Result of the operation
    """
    try:
        # Win+Tab opens Task View
        VK_LWIN = 0x5B
        VK_TAB = 0x09

        ctypes.windll.user32.keybd_event(VK_LWIN, 0, 0, 0)
        ctypes.windll.user32.keybd_event(VK_TAB, 0, 0, 0)
        ctypes.windll.user32.keybd_event(VK_TAB, 0, 2, 0)
        ctypes.windll.user32.keybd_event(VK_LWIN, 0, 2, 0)

        return {"result": "Opened Task View"}

    except Exception as e:
        return {"result": f"Error: {str(e)}"}


def open_start_menu() -> dict:
    """Open the Windows Start Menu.

    Returns:
        dict: Result of the operation
    """
    try:
        ctypes.windll.user32.keybd_event(0x5B, 0, 0, 0)  # Win key down
        ctypes.windll.user32.keybd_event(0x5B, 0, 2, 0)  # Win key up
        return {"result": "Opened Start Menu"}

    except Exception as e:
        return {"result": f"Error: {str(e)}"}


def open_search() -> dict:
    """Open Windows Search.

    Returns:
        dict: Result of the operation
    """
    try:
        # Win+S opens Search
        VK_LWIN = 0x5B
        VK_S = 0x53

        ctypes.windll.user32.keybd_event(VK_LWIN, 0, 0, 0)
        ctypes.windll.user32.keybd_event(VK_S, 0, 0, 0)
        ctypes.windll.user32.keybd_event(VK_S, 0, 2, 0)
        ctypes.windll.user32.keybd_event(VK_LWIN, 0, 2, 0)

        return {"result": "Opened Windows Search"}

    except Exception as e:
        return {"result": f"Error: {str(e)}"}


def open_file_explorer(path: str = None) -> dict:
    """Open File Explorer, optionally to a specific path.

    Args:
        path: Optional path to open (e.g., 'Downloads', 'Documents', 'C:\\Users')

    Returns:
        dict: Result of the operation
    """
    try:
        # Common folder shortcuts
        special_folders = {
            "downloads": os.path.join(os.environ.get("USERPROFILE", ""), "Downloads"),
            "documents": os.path.join(os.environ.get("USERPROFILE", ""), "Documents"),
            "desktop": os.path.join(os.environ.get("USERPROFILE", ""), "Desktop"),
            "pictures": os.path.join(os.environ.get("USERPROFILE", ""), "Pictures"),
            "music": os.path.join(os.environ.get("USERPROFILE", ""), "Music"),
            "videos": os.path.join(os.environ.get("USERPROFILE", ""), "Videos"),
            "home": os.environ.get("USERPROFILE", ""),
            "user": os.environ.get("USERPROFILE", ""),
        }

        if path:
            path_lower = path.lower().strip()
            actual_path = special_folders.get(path_lower, os.path.expandvars(os.path.expanduser(path)))
            subprocess.Popen(["explorer", actual_path])
            return {"result": f"Opened File Explorer at {actual_path}"}
        else:
            subprocess.Popen(["explorer"])
            return {"result": "Opened File Explorer"}

    except Exception as e:
        return {"result": f"Error: {str(e)}"}


# Tool declarations for Gemini (voice-friendly only)
AUTOMATION_TOOL_DECLARATIONS = [
    {
        "name": "toggle_wifi",
        "description": "Turn Wi-Fi on or off.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "enable": {
                    "type": "BOOLEAN",
                    "description": "True to turn on, False to turn off. If not specified, toggles current state.",
                },
            },
            "required": [],
        },
    },
    {
        "name": "toggle_bluetooth",
        "description": "Turn Bluetooth on or off.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "enable": {
                    "type": "BOOLEAN",
                    "description": "True to turn on, False to turn off. If not specified, toggles current state.",
                },
            },
            "required": [],
        },
    },
    {
        "name": "toggle_dark_mode",
        "description": "Switch between Windows dark mode and light mode.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "enable": {
                    "type": "BOOLEAN",
                    "description": "True for dark mode, False for light mode. If not specified, toggles current mode.",
                },
            },
            "required": [],
        },
    },
    {
        "name": "open_settings_page",
        "description": "Open a specific Windows Settings page. Options: wifi, bluetooth, display, sound, battery, storage, apps, notifications, privacy, update, personalization, time, keyboard, mouse.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "page": {
                    "type": "STRING",
                    "description": "Name of settings page to open (e.g., 'wifi', 'bluetooth', 'display', 'sound', 'battery')",
                },
            },
            "required": ["page"],
        },
    },
    {
        "name": "get_current_time",
        "description": "Get the current date and time.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "show_desktop",
        "description": "Show the desktop by minimizing all windows. Same as pressing Win+D.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "switch_window",
        "description": "Switch to the next open window. Same as pressing Alt+Tab once.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "switch_virtual_desktop",
        "description": "Switch between Windows virtual desktops.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "direction": {
                    "type": "STRING",
                    "description": "'next' to go right, 'previous' to go left",
                },
            },
            "required": ["direction"],
        },
    },
    {
        "name": "goto_desktop",
        "description": "Switch to a specific virtual desktop by number. Use Alt+1 through Alt+8 to switch to desktops 1-8.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "number": {
                    "type": "INTEGER",
                    "description": "Desktop number from 1 to 8",
                },
            },
            "required": ["number"],
        },
    },
    {
        "name": "open_action_center",
        "description": "Open Windows Action Center / Quick Settings panel. Same as pressing Win+A.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "open_task_view",
        "description": "Open Task View to see all open windows and virtual desktops. Same as pressing Win+Tab.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "open_start_menu",
        "description": "Open the Windows Start Menu.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "open_search",
        "description": "Open Windows Search. Same as pressing Win+S.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "open_file_explorer",
        "description": "Open File Explorer, optionally to a specific folder like Downloads, Documents, Desktop, Pictures.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "path": {
                    "type": "STRING",
                    "description": "Folder to open: 'downloads', 'documents', 'desktop', 'pictures', 'music', 'videos', or any path",
                },
            },
            "required": [],
        },
    },
    {
        "name": "empty_recycle_bin",
        "description": "Empty the Windows Recycle Bin to free up disk space.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
]
