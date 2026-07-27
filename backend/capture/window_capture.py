import os
import sys
import subprocess
import mss
import numpy as np
from PIL import Image

def get_active_window_bounds():
    """
    Retrieves the coordinate boundaries (x, y, w, h) of the active window on macOS.
    Returns None if it fails or if the OS is not macOS.
    """
    if sys.platform != 'darwin':
        return None
        
    try:
        # AppleScript to fetch coordinates of the frontmost window
        cmd = 'tell application "System Events" to tell (first process whose frontmost is true) to tell window 1 to return {position, size}'
        proc = subprocess.Popen(['osascript', '-e', cmd], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        out, err = proc.communicate()
        
        if proc.returncode == 0:
            output_str = out.decode('utf-8').strip()
            # Expected format: "x, y, w, h" (e.g. "100, 200, 800, 600")
            parts = [int(p.strip()) for p in output_str.split(',')]
            if len(parts) == 4:
                return {
                    'left': parts[0],
                    'top': parts[1],
                    'width': parts[2],
                    'height': parts[3]
                }
    except Exception as e:
        print(f"Error querying active window coordinates: {e}")
    return None

def capture_active_window():
    """
    Captures the active window area using mss.
    Falls back to capturing the primary screen if window bounds query fails.
    
    Returns:
        image (PIL.Image): Captured image.
        bounds (dict): Coordinates used for capturing.
    """
    try:
        bounds = get_active_window_bounds()
        
        with mss.mss() as sct:
            if bounds:
                # Validate coordinates are reasonable
                # MSS expects a dict with left, top, width, height
                # Ensure width and height are greater than zero
                if bounds['width'] > 0 and bounds['height'] > 0:
                    sct_img = sct.grab(bounds)
                    img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
                    return img, bounds
            
            # Fallback to primary screen
            monitor = sct.monitors[1]
            sct_img = sct.grab(monitor)
            img = Image.frombytes("RGB", sct_img.size, sct_img.bgra, "raw", "BGRX")
            return img, monitor
            
    except Exception as e:
        print(f"Error capturing screen: {e}")
        # Return a black 224x224 placeholder image as fallback to avoid crashing the loop
        placeholder = Image.new('RGB', (224, 224), color='black')
        return placeholder, {'left': 0, 'top': 0, 'width': 224, 'height': 224}
