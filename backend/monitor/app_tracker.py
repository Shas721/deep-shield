import sys
import subprocess

def get_active_app_info():
    """
    Retrieves information about the currently active application and window title.
    
    Returns:
        app_name (str): The name of the frontmost application.
        window_title (str): The title of the frontmost window.
    """
    if sys.platform != 'darwin':
        # Simple fallback for Windows/Linux if executed outside macOS in tests
        return "Windows App", "Active Screen"
        
    try:
        # 1. Fetch application name
        cmd_app = 'tell application "System Events" to get name of first process whose frontmost is true'
        proc_app = subprocess.Popen(['osascript', '-e', cmd_app], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        out_app, _ = proc_app.communicate()
        app_name = out_app.decode('utf-8').strip() if proc_app.returncode == 0 else "Unknown App"
        
        # 2. Fetch window title
        cmd_title = 'tell application "System Events" to get title of window 1 of (first process whose frontmost is true)'
        proc_title = subprocess.Popen(['osascript', '-e', cmd_title], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        out_title, _ = proc_title.communicate()
        window_title = out_title.decode('utf-8').strip() if proc_title.returncode == 0 else "Unknown Window"
        
        # Standard cleanups for web browsers to find tabs
        if app_name in ["Google Chrome", "Safari", "Firefox", "Microsoft Edge"]:
            # If application name is Chrome, we try to classify it as browser web pages
            if "youtube" in window_title.lower():
                app_name = "YouTube (Browser)"
            elif "facebook" in window_title.lower():
                app_name = "Facebook (Browser)"
            elif "instagram" in window_title.lower():
                app_name = "Instagram (Browser)"
            elif "twitter" in window_title.lower() or "x.com" in window_title.lower():
                app_name = "X/Twitter (Browser)"
            elif "linkedin" in window_title.lower():
                app_name = "LinkedIn (Browser)"
                
        return app_name, window_title
        
    except Exception as e:
        print(f"Error querying active application logs: {e}")
        return "System Desk", "Active Workspace"
