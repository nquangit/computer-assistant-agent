"""
Notification Tools
Toast notifications and timers.
"""

import threading
import time


# Store active timers for potential cancellation
_active_timers = {}


def show_notification(title: str, message: str, duration: int = 5) -> dict:
    """Show a Windows toast notification.

    Args:
        title: Notification title
        message: Notification message
        duration: Duration in seconds (default: 5)

    Returns:
        dict: Result of the operation
    """
    try:
        try:
            from plyer import notification as plyer_notification

            plyer_notification.notify(
                title=title,
                message=message,
                timeout=duration,
            )
            return {"result": f"Notification shown: {title}"}

        except ImportError:
            try:
                from win10toast import ToastNotifier

                toaster = ToastNotifier()
                toaster.show_toast(
                    title,
                    message,
                    duration=duration,
                    threaded=True,
                )
                return {"result": f"Notification shown: {title}"}

            except ImportError:
                # Fallback using PowerShell
                import subprocess

                # Escape quotes in the message
                title_escaped = title.replace("'", "''")
                message_escaped = message.replace("'", "''")

                script = f'''
                [Windows.UI.Notifications.ToastNotificationManager, Windows.UI.Notifications, ContentType = WindowsRuntime] | Out-Null
                [Windows.Data.Xml.Dom.XmlDocument, Windows.Data.Xml.Dom.XmlDocument, ContentType = WindowsRuntime] | Out-Null
                
                $template = @"
                <toast>
                    <visual>
                        <binding template="ToastText02">
                            <text id="1">{title_escaped}</text>
                            <text id="2">{message_escaped}</text>
                        </binding>
                    </visual>
                </toast>
"@
                
                $xml = New-Object Windows.Data.Xml.Dom.XmlDocument
                $xml.LoadXml($template)
                $toast = [Windows.UI.Notifications.ToastNotification]::new($xml)
                [Windows.UI.Notifications.ToastNotificationManager]::CreateToastNotifier("PC Assistant").Show($toast)
                '''
                
                subprocess.run(["powershell", "-Command", script], capture_output=True)
                return {"result": f"Notification shown: {title}"}

    except Exception as e:
        return {"result": f"Error showing notification: {str(e)}"}


def set_timer(seconds: int, message: str = "Timer finished!") -> dict:
    """Set a timer that shows a notification when complete.

    Args:
        seconds: Duration in seconds
        message: Message to show when timer completes

    Returns:
        dict: Result of the operation
    """
    try:
        import uuid

        timer_id = str(uuid.uuid4())[:8]

        def timer_callback():
            show_notification("Timer", message)
            if timer_id in _active_timers:
                del _active_timers[timer_id]

        timer = threading.Timer(seconds, timer_callback)
        timer.daemon = True
        timer.start()
        
        _active_timers[timer_id] = timer

        if seconds >= 60:
            time_str = f"{seconds // 60} minute(s) and {seconds % 60} second(s)"
        else:
            time_str = f"{seconds} second(s)"

        return {"result": f"Timer set for {time_str}. Timer ID: {timer_id}"}

    except Exception as e:
        return {"result": f"Error setting timer: {str(e)}"}


def cancel_timer(timer_id: str) -> dict:
    """Cancel an active timer.

    Args:
        timer_id: Timer ID returned by set_timer

    Returns:
        dict: Result of the operation
    """
    try:
        if timer_id in _active_timers:
            _active_timers[timer_id].cancel()
            del _active_timers[timer_id]
            return {"result": f"Timer {timer_id} cancelled"}
        else:
            return {"result": f"Timer {timer_id} not found or already completed"}

    except Exception as e:
        return {"result": f"Error cancelling timer: {str(e)}"}


def set_alarm(time_str: str, message: str = "Alarm!") -> dict:
    """Set an alarm for a specific time.

    Args:
        time_str: Time in HH:MM format (24-hour) or HH:MM AM/PM format
        message: Message to show when alarm triggers

    Returns:
        dict: Result of the operation
    """
    try:
        from datetime import datetime, timedelta

        now = datetime.now()
        
        # Try parsing different time formats
        alarm_time = None
        for fmt in ["%H:%M", "%I:%M %p", "%I:%M%p"]:
            try:
                parsed = datetime.strptime(time_str, fmt)
                alarm_time = now.replace(
                    hour=parsed.hour,
                    minute=parsed.minute,
                    second=0,
                    microsecond=0
                )
                break
            except ValueError:
                continue

        if alarm_time is None:
            return {"result": f"Invalid time format: {time_str}. Use HH:MM (24-hour) or HH:MM AM/PM"}

        # If alarm time has passed today, set for tomorrow
        if alarm_time <= now:
            alarm_time += timedelta(days=1)

        # Calculate seconds until alarm
        seconds_until = (alarm_time - now).total_seconds()
        
        # Use set_timer internally
        result = set_timer(int(seconds_until), message)
        
        formatted_time = alarm_time.strftime("%I:%M %p")
        return {"result": f"Alarm set for {formatted_time}"}

    except Exception as e:
        return {"result": f"Error setting alarm: {str(e)}"}


# Tool declarations for Gemini
NOTIFICATION_TOOL_DECLARATIONS = [
    {
        "name": "show_notification",
        "description": "Show a Windows toast notification on the desktop.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "title": {
                    "type": "STRING",
                    "description": "Notification title",
                },
                "message": {
                    "type": "STRING",
                    "description": "Notification message/body",
                },
                "duration": {
                    "type": "INTEGER",
                    "description": "How long to show notification in seconds (default: 5)",
                },
            },
            "required": ["title", "message"],
        },
    },
    {
        "name": "set_timer",
        "description": "Set a countdown timer that shows a notification when complete.",
        "parameters": {
            "type": "OBJECT",
            "properties": {
                "seconds": {
                    "type": "INTEGER",
                    "description": "Timer duration in seconds",
                },
                "message": {
                    "type": "STRING",
                    "description": "Message to show when timer completes (default: 'Timer finished!')",
                },
            },
            "required": ["seconds"],
        },
    },
]
