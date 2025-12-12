# Tools Package for Gemini Live PC Assistant
# This package provides modular voice-friendly tools for controlling the PC

from .application import launch_application, APPLICATION_TOOL_DECLARATION
from .system import (
    adjust_volume,
    set_brightness,
    shutdown_pc,
    lock_screen,
    get_system_info,
    SYSTEM_TOOL_DECLARATIONS,
)
from .media import media_control, take_screenshot, MEDIA_TOOL_DECLARATIONS
from .window_manager import (
    list_windows,
    focus_window,
    close_window,
    minimize_window,
    maximize_window,
    WINDOW_TOOL_DECLARATIONS,
)
from .file_manager import (
    search_files,
    open_file,
    create_folder,
    move_file,
    get_recent_files,
    FILE_TOOL_DECLARATIONS,
)
from .clipboard import (
    copy_to_clipboard,
    get_clipboard,
    clear_clipboard,
    CLIPBOARD_TOOL_DECLARATIONS,
)
from .input_control import (
    type_text,
    press_hotkey,
    undo,
    redo,
    copy,
    paste,
    cut,
    select_all,
    save,
    find,
    new_tab,
    close_tab,
    refresh,
    fullscreen,
    zoom_in,
    zoom_out,
    zoom_reset,
    INPUT_TOOL_DECLARATIONS,
)
from .browser import open_url, google_search, youtube_search, BROWSER_TOOL_DECLARATIONS
from .notification import show_notification, set_timer, NOTIFICATION_TOOL_DECLARATIONS
from .automation import (
    toggle_wifi,
    toggle_bluetooth,
    toggle_dark_mode,
    open_settings_page,
    get_current_time,
    show_desktop,
    switch_window,
    switch_virtual_desktop,
    goto_desktop,
    open_action_center,
    open_task_view,
    open_start_menu,
    open_search,
    open_file_explorer,
    empty_recycle_bin,
    AUTOMATION_TOOL_DECLARATIONS,
)

# Combine all tool declarations
ALL_TOOL_DECLARATIONS = (
    [APPLICATION_TOOL_DECLARATION]
    + SYSTEM_TOOL_DECLARATIONS
    + MEDIA_TOOL_DECLARATIONS
    + WINDOW_TOOL_DECLARATIONS
    + FILE_TOOL_DECLARATIONS
    + CLIPBOARD_TOOL_DECLARATIONS
    + INPUT_TOOL_DECLARATIONS
    + BROWSER_TOOL_DECLARATIONS
    + NOTIFICATION_TOOL_DECLARATIONS
    + AUTOMATION_TOOL_DECLARATIONS
)

# Tools configuration for Gemini
TOOLS = [
    {"google_search": {}},
    {"function_declarations": ALL_TOOL_DECLARATIONS},
]

# Tool function mapping for dispatcher
TOOL_FUNCTIONS = {
    # Application
    "launch_application": launch_application,
    # System
    "adjust_volume": adjust_volume,
    "set_brightness": set_brightness,
    "shutdown_pc": shutdown_pc,
    "lock_screen": lock_screen,
    "get_system_info": get_system_info,
    # Media
    "media_control": media_control,
    "take_screenshot": take_screenshot,
    # Window
    "list_windows": list_windows,
    "focus_window": focus_window,
    "close_window": close_window,
    "minimize_window": minimize_window,
    "maximize_window": maximize_window,
    # File
    "search_files": search_files,
    "open_file": open_file,
    "create_folder": create_folder,
    "move_file": move_file,
    "get_recent_files": get_recent_files,
    # Clipboard
    "copy_to_clipboard": copy_to_clipboard,
    "get_clipboard": get_clipboard,
    "clear_clipboard": clear_clipboard,
    # Input
    "type_text": type_text,
    "press_hotkey": press_hotkey,
    "undo": undo,
    "redo": redo,
    "copy": copy,
    "paste": paste,
    "cut": cut,
    "select_all": select_all,
    "save": save,
    "find": find,
    "new_tab": new_tab,
    "close_tab": close_tab,
    "refresh": refresh,
    "fullscreen": fullscreen,
    "zoom_in": zoom_in,
    "zoom_out": zoom_out,
    "zoom_reset": zoom_reset,
    # Browser
    "open_url": open_url,
    "google_search": google_search,
    "youtube_search": youtube_search,
    # Notification
    "show_notification": show_notification,
    "set_timer": set_timer,
    # Automation (voice-friendly system controls)
    "toggle_wifi": toggle_wifi,
    "toggle_bluetooth": toggle_bluetooth,
    "toggle_dark_mode": toggle_dark_mode,
    "open_settings_page": open_settings_page,
    "get_current_time": get_current_time,
    "show_desktop": show_desktop,
    "switch_window": switch_window,
    "switch_virtual_desktop": switch_virtual_desktop,
    "goto_desktop": goto_desktop,
    "open_action_center": open_action_center,
    "open_task_view": open_task_view,
    "open_start_menu": open_start_menu,
    "open_search": open_search,
    "open_file_explorer": open_file_explorer,
    "empty_recycle_bin": empty_recycle_bin,
}


async def handle_tool_call(function_name: str, args: dict) -> dict:
    """
    Unified tool call dispatcher.

    Args:
        function_name: Name of the function to call
        args: Dictionary of arguments to pass to the function

    Returns:
        dict: Result of the function call
    """
    import asyncio

    if function_name not in TOOL_FUNCTIONS:
        return {"result": f"Error: Unknown function '{function_name}'"}

    try:
        func = TOOL_FUNCTIONS[function_name]
        # Run the function in a thread to avoid blocking
        result = await asyncio.to_thread(func, **args)
        return result
    except TypeError as e:
        # Handle missing/extra arguments gracefully
        if "required positional argument" in str(e):
            return {"result": f"Error: Missing required argument for {function_name}"}
        elif "unexpected keyword argument" in str(e):
            return {"result": f"Error: Invalid argument for {function_name}"}
        return {"result": f"Error executing {function_name}: {str(e)}"}
    except Exception as e:
        return {"result": f"Error executing {function_name}: {str(e)}"}
