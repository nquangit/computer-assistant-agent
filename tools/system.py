"""
System Control Tools
Volume, brightness, shutdown, lock, and system information.
"""

import os
import subprocess
import ctypes


def adjust_volume(action: str, level: int = None) -> dict:
    """Adjust system volume.

    Args:
        action: One of 'set', 'increase', 'decrease', 'mute', 'unmute'
        level: Volume level (0-100) for 'set', or amount to change for increase/decrease

    Returns:
        dict: Result of the operation
    """
    try:
        # Try using pycaw for precise control
        try:
            from ctypes import POINTER, cast
            from comtypes import CLSCTX_ALL
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(
                IAudioEndpointVolume._iid_, CLSCTX_ALL, None
            )
            volume = cast(interface, POINTER(IAudioEndpointVolume))

            if action == "mute":
                volume.SetMute(1, None)
                return {"result": "System muted"}
            elif action == "unmute":
                volume.SetMute(0, None)
                return {"result": "System unmuted"}
            elif action == "set" and level is not None:
                # Convert 0-100 to 0.0-1.0
                volume.SetMasterVolumeLevelScalar(level / 100.0, None)
                return {"result": f"Volume set to {level}%"}
            elif action == "increase":
                current = volume.GetMasterVolumeLevelScalar() * 100
                new_level = min(100, current + (level or 10))
                volume.SetMasterVolumeLevelScalar(new_level / 100.0, None)
                return {"result": f"Volume increased to {int(new_level)}%"}
            elif action == "decrease":
                current = volume.GetMasterVolumeLevelScalar() * 100
                new_level = max(0, current - (level or 10))
                volume.SetMasterVolumeLevelScalar(new_level / 100.0, None)
                return {"result": f"Volume decreased to {int(new_level)}%"}
            else:
                return {"result": f"Invalid action: {action}"}

        except ImportError:
            # Fallback using keyboard media keys (no pycaw needed)
            import ctypes

            VK_VOLUME_MUTE = 0xAD
            VK_VOLUME_DOWN = 0xAE
            VK_VOLUME_UP = 0xAF

            if action == "mute" or action == "unmute":
                ctypes.windll.user32.keybd_event(VK_VOLUME_MUTE, 0, 0, 0)
                ctypes.windll.user32.keybd_event(VK_VOLUME_MUTE, 0, 2, 0)
                return {"result": "Mute toggled"}
            elif action == "increase":
                steps = level or 10
                for _ in range(steps // 2):  # Each press is ~2%
                    ctypes.windll.user32.keybd_event(VK_VOLUME_UP, 0, 0, 0)
                    ctypes.windll.user32.keybd_event(VK_VOLUME_UP, 0, 2, 0)
                return {"result": f"Volume increased by ~{steps}%"}
            elif action == "decrease":
                steps = level or 10
                for _ in range(steps // 2):
                    ctypes.windll.user32.keybd_event(VK_VOLUME_DOWN, 0, 0, 0)
                    ctypes.windll.user32.keybd_event(VK_VOLUME_DOWN, 0, 2, 0)
                return {"result": f"Volume decreased by ~{steps}%"}
            else:
                return {"result": "Error: pycaw library required for precise volume control. Please install with: pip install pycaw comtypes"}

    except Exception as e:
        return {"result": f"Error adjusting volume: {str(e)}"}




def set_brightness(level: int) -> dict:
    """Set screen brightness.

    Args:
        level: Brightness level (0-100)

    Returns:
        dict: Result of the operation
    """
    try:
        try:
            import screen_brightness_control as sbc

            sbc.set_brightness(level)
            return {"result": f"Brightness set to {level}%"}
        except ImportError:
            # Fallback to PowerShell/WMI
            try:
                subprocess.run(
                    [
                        "powershell",
                        "-Command",
                        f"(Get-WmiObject -Namespace root/WMI -Class WmiMonitorBrightnessMethods).WmiSetBrightness(1,{level})",
                    ],
                    capture_output=True,
                    check=True,
                )
                return {"result": f"Brightness set to {level}%"}
            except subprocess.CalledProcessError:
                return {"result": "Error: Could not set brightness. This may not work on desktop monitors."}
    except Exception as e:
        return {"result": f"Error setting brightness: {str(e)}"}


def shutdown_pc(action: str, delay: int = 0) -> dict:
    """Shutdown, restart, sleep, or hibernate the PC.

    Args:
        action: One of 'shutdown', 'restart', 'sleep', 'hibernate', 'cancel'
        delay: Delay in seconds before action (default: 0)

    Returns:
        dict: Result of the operation
    """
    try:
        if action == "shutdown":
            subprocess.run(["shutdown", "/s", "/t", str(delay)], check=True)
            return {"result": f"Shutting down in {delay} seconds"}
        elif action == "restart":
            subprocess.run(["shutdown", "/r", "/t", str(delay)], check=True)
            return {"result": f"Restarting in {delay} seconds"}
        elif action == "sleep":
            # Use PowerShell for sleep
            subprocess.run(
                ["powershell", "-Command", "Add-Type -AssemblyName System.Windows.Forms; [System.Windows.Forms.Application]::SetSuspendState('Suspend', $false, $false)"],
                check=True,
            )
            return {"result": "Going to sleep"}
        elif action == "hibernate":
            subprocess.run(["shutdown", "/h"], check=True)
            return {"result": "Hibernating"}
        elif action == "cancel":
            subprocess.run(["shutdown", "/a"], check=True)
            return {"result": "Shutdown cancelled"}
        else:
            return {"result": f"Invalid action: {action}. Use 'shutdown', 'restart', 'sleep', 'hibernate', or 'cancel'"}
    except Exception as e:
        return {"result": f"Error: {str(e)}"}


def lock_screen() -> dict:
    """Lock the computer screen.

    Returns:
        dict: Result of the operation
    """
    try:
        ctypes.windll.user32.LockWorkStation()
        return {"result": "Screen locked"}
    except Exception as e:
        return {"result": f"Error locking screen: {str(e)}"}


def get_system_info() -> dict:
    """Get system information including CPU, RAM, disk, and battery status.

    Returns:
        dict: System information
    """
    try:
        try:
            import psutil

            # CPU info
            cpu_percent = psutil.cpu_percent(interval=1)
            cpu_count = psutil.cpu_count()

            # Memory info
            memory = psutil.virtual_memory()
            ram_total = round(memory.total / (1024**3), 2)
            ram_used = round(memory.used / (1024**3), 2)
            ram_percent = memory.percent

            # Disk info
            disk = psutil.disk_usage("/")
            disk_total = round(disk.total / (1024**3), 2)
            disk_used = round(disk.used / (1024**3), 2)
            disk_percent = disk.percent

            # Battery info
            battery_info = "No battery (desktop)"
            try:
                battery = psutil.sensors_battery()
                if battery:
                    status = "Charging" if battery.power_plugged else "Discharging"
                    battery_info = f"{battery.percent}% ({status})"
            except:
                pass

            info = {
                "cpu": f"{cpu_percent}% usage ({cpu_count} cores)",
                "ram": f"{ram_used}/{ram_total} GB ({ram_percent}%)",
                "disk": f"{disk_used}/{disk_total} GB ({disk_percent}%)",
                "battery": battery_info,
            }

            return {"result": info}

        except ImportError:
            return {"result": "Error: psutil library required. Please install with: pip install psutil"}

    except Exception as e:
        return {"result": f"Error getting system info: {str(e)}"}


# Tool declarations for Gemini
SYSTEM_TOOL_DECLARATIONS = [
    {
        "name": "adjust_volume",
        "description": "Adjust the system volume. Can set to a specific level, increase, decrease, mute, or unmute.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {
                    "type": "STRING",
                    "description": "Action to perform: 'set', 'increase', 'decrease', 'mute', or 'unmute'",
                },
                "level": {
                    "type": "INTEGER",
                    "description": "For 'set': volume level 0-100. For 'increase'/'decrease': amount to change (default 10)",
                },
            },
            "required": ["action"],
        },
    },
    {
        "name": "set_brightness",
        "description": "Set the screen brightness level. May not work on desktop monitors.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "level": {
                    "type": "INTEGER",
                    "description": "Brightness level from 0 to 100",
                },
            },
            "required": ["level"],
        },
    },
    {
        "name": "shutdown_pc",
        "description": "Shutdown, restart, sleep, or hibernate the computer.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {
                    "type": "STRING",
                    "description": "Action: 'shutdown', 'restart', 'sleep', 'hibernate', or 'cancel'",
                },
                "delay": {
                    "type": "INTEGER",
                    "description": "Delay in seconds before the action (default: 0)",
                },
            },
            "required": ["action"],
        },
    },
    {
        "name": "lock_screen",
        "description": "Lock the computer screen immediately.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
    {
        "name": "get_system_info",
        "description": "Get current system information including CPU usage, RAM usage, disk space, and battery status.",
        "parameters": {
            "type": "OBJECT",
            "properties": {},
            "required": [],
        },
    },
]
