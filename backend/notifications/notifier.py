import os
import sys
import subprocess

def show_desktop_notification(title, message):
    """
    Shows a native OS notification.
    Designed primarily for macOS using AppleScript, with custom fallbacks.
    """
    # Clean quotes for AppleScript syntax safety
    safe_title = title.replace('"', '\\"')
    safe_message = message.replace('"', '\\"')
    
    if sys.platform == 'darwin':
        try:
            # macOS native notification command
            script = f'display notification "{safe_message}" with title "{safe_title}"'
            subprocess.run(['osascript', '-e', script], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return True
        except Exception as e:
            print(f"Error issuing macOS notification: {e}")
            
    # Simple console logger fallback if running on other platforms or headless
    print(f"\n[ALERT] {title}: {message}\n")
    return False
