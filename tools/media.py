"""
Media Control Tools
Play/pause, next/previous track, mute, and screenshot.
"""

import os
import subprocess
from datetime import datetime


def media_control(action: str) -> dict:
    """Control media playback.

    Args:
        action: One of 'play_pause', 'next', 'previous', 'stop', 'mute'

    Returns:
        dict: Result of the operation
    """
    try:
        # Virtual key codes for media keys
        VK_MEDIA_PLAY_PAUSE = 0xB3
        VK_MEDIA_NEXT_TRACK = 0xB0
        VK_MEDIA_PREV_TRACK = 0xB1
        VK_MEDIA_STOP = 0xB2
        VK_VOLUME_MUTE = 0xAD

        try:
            from pynput.keyboard import Key, Controller

            keyboard = Controller()

            action_map = {
                "play_pause": Key.media_play_pause,
                "play": Key.media_play_pause,
                "pause": Key.media_play_pause,
                "next": Key.media_next,
                "previous": Key.media_previous,
                "stop": Key.media_stop if hasattr(Key, 'media_stop') else None,
                "mute": Key.media_volume_mute,
            }

            key = action_map.get(action.lower())
            if key:
                keyboard.press(key)
                keyboard.release(key)
                return {"result": f"Media {action} executed"}
            else:
                return {"result": f"Invalid action: {action}"}

        except ImportError:
            # Fallback using ctypes
            import ctypes

            key_map = {
                "play_pause": VK_MEDIA_PLAY_PAUSE,
                "play": VK_MEDIA_PLAY_PAUSE,
                "pause": VK_MEDIA_PLAY_PAUSE,
                "next": VK_MEDIA_NEXT_TRACK,
                "previous": VK_MEDIA_PREV_TRACK,
                "stop": VK_MEDIA_STOP,
                "mute": VK_VOLUME_MUTE,
            }

            vk_code = key_map.get(action.lower())
            if vk_code:
                # Simulate key press using keybd_event
                KEYEVENTF_EXTENDEDKEY = 0x0001
                KEYEVENTF_KEYUP = 0x0002

                ctypes.windll.user32.keybd_event(vk_code, 0, KEYEVENTF_EXTENDEDKEY, 0)
                ctypes.windll.user32.keybd_event(vk_code, 0, KEYEVENTF_EXTENDEDKEY | KEYEVENTF_KEYUP, 0)
                return {"result": f"Media {action} executed"}
            else:
                return {"result": f"Invalid action: {action}"}

    except Exception as e:
        return {"result": f"Error controlling media: {str(e)}"}


def take_screenshot(filename: str = None, region: str = None) -> dict:
    """Take a screenshot of the screen.

    Args:
        filename: Optional filename to save (default: screenshot_YYYYMMDD_HHMMSS.png)
        region: Optional region 'full', 'primary', or monitor number (default: full)

    Returns:
        dict: Result with file path
    """
    try:
        import mss
        import mss.tools

        # Generate default filename if not provided
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"screenshot_{timestamp}.png"

        # Ensure it has an extension
        if not filename.endswith(('.png', '.jpg', '.jpeg')):
            filename += '.png'

        # Create screenshots directory in user's Pictures
        pictures_dir = os.path.join(os.environ.get("USERPROFILE", ""), "Pictures", "Screenshots")
        os.makedirs(pictures_dir, exist_ok=True)
        
        filepath = os.path.join(pictures_dir, filename)

        with mss.mss() as sct:
            # Determine which monitor to capture
            if region == "primary" or region == "1":
                monitor = sct.monitors[1]  # Primary monitor
            elif region and region.isdigit():
                monitor_num = int(region)
                if monitor_num < len(sct.monitors):
                    monitor = sct.monitors[monitor_num]
                else:
                    monitor = sct.monitors[0]  # Full virtual screen
            else:
                monitor = sct.monitors[0]  # Full virtual screen (all monitors)

            # Capture and save
            screenshot = sct.grab(monitor)
            mss.tools.to_png(screenshot.rgb, screenshot.size, output=filepath)

        return {"result": f"Screenshot saved to {filepath}"}

    except Exception as e:
        return {"result": f"Error taking screenshot: {str(e)}"}


# Tool declarations for Gemini
MEDIA_TOOL_DECLARATIONS = [
    {
        "name": "media_control",
        "description": "Control media playback. Works with any media player that responds to system media keys (Spotify, YouTube, VLC, etc.).",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "action": {
                    "type": "STRING",
                    "description": "Action to perform: 'play_pause', 'play', 'pause', 'next', 'previous', 'stop', or 'mute'",
                },
            },
            "required": ["action"],
        },
    },
    {
        "name": "take_screenshot",
        "description": "Take a screenshot of the screen and save it to the Pictures/Screenshots folder.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "filename": {
                    "type": "STRING",
                    "description": "Optional filename for the screenshot. Default: screenshot_YYYYMMDD_HHMMSS.png",
                },
                "region": {
                    "type": "STRING",
                    "description": "Optional region: 'full' for all monitors, 'primary' for main monitor, or monitor number",
                },
            },
            "required": [],
        },
    },
]
