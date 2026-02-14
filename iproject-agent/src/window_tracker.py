"""
Window tracker module for iProject Agent
"""
import win32gui
import win32process
import psutil


class WindowTracker:
    def __init__(self):
        pass
    
    def get_active_window_title(self):
        """Get the title of the currently active window"""
        try:
            hwnd = win32gui.GetForegroundWindow()
            title = win32gui.GetWindowText(hwnd)
            return title if title else "Desktop"
        except Exception as e:
            return "Unknown"
    
    def get_active_process_name(self):
        """Get the name of the process owning the active window"""
        try:
            hwnd = win32gui.GetForegroundWindow()
            _, pid = win32process.GetWindowThreadProcessId(hwnd)
            process = psutil.Process(pid)
            return process.name()
        except Exception:
            return "Unknown"
    
    def get_window_info(self):
        """
        Get comprehensive information about the active window
        
        Returns:
            dict: Window information including title and process name
        """
        return {
            "title": self.get_active_window_title(),
            "process": self.get_active_process_name()
        }


if __name__ == "__main__":
    # Test window tracking
    tracker = WindowTracker()
    info = tracker.get_window_info()
    print(f"Active window: {info['title']}")
    print(f"Process: {info['process']}")
