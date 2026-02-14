"""
Screen lock module for iProject Agent
"""
import tkinter as tk
from tkinter import font
import threading
from pynput import mouse, keyboard


class ScreenLock:
    def __init__(self):
        self.window = None
        self.locked = False
        self.message = "Screen Locked by Teacher"
        self.mouse_listener = None
        self.keyboard_listener = None
    
    def lock(self, message=None):
        """Lock the screen with an overlay"""
        if self.locked:
            return
        
        if message:
            self.message = message
        
        self.locked = True
        
        # Create the lock window in a separate thread
        lock_thread = threading.Thread(target=self._create_lock_window, daemon=True)
        lock_thread.start()
        
        # Block input
        self._block_input()
    
    def unlock(self):
        """Unlock the screen"""
        if not self.locked:
            return
        
        self.locked = False
        
        # Unblock input
        self._unblock_input()
        
        # Destroy window
        if self.window:
            try:
                self.window.destroy()
                self.window = None
            except:
                pass
    
    def _create_lock_window(self):
        """Create a fullscreen overlay window"""
        self.window = tk.Tk()
        self.window.title("iProject")
        
        # Make fullscreen
        self.window.attributes('-fullscreen', True)
        self.window.attributes('-topmost', True)
        
        # Black background
        self.window.configure(bg='black')
        
        # Disable window decorations
        self.window.overrideredirect(True)
        
        # Get screen dimensions
        screen_width = self.window.winfo_screenwidth()
        screen_height = self.window.winfo_screenheight()
        
        # Create message label
        custom_font = font.Font(family="Arial", size=32, weight="bold")
        label = tk.Label(
            self.window,
            text=self.message,
            font=custom_font,
            fg='white',
            bg='black'
        )
        label.place(relx=0.5, rely=0.5, anchor='center')
        
        # Prevent closing
        self.window.protocol("WM_DELETE_WINDOW", lambda: None)
        
        # Bind keys (do nothing)
        self.window.bind('<Key>', lambda e: 'break')
        
        # Start the window loop
        self.window.mainloop()
    
    def _block_input(self):
        """Block keyboard and mouse input"""
        # Block mouse clicks
        def on_click(x, y, button, pressed):
            return False  # Suppress the event
        
        # Block keyboard
        def on_press(key):
            return False  # Suppress the event
        
        self.mouse_listener = mouse.Listener(on_click=on_click, suppress=True)
        self.keyboard_listener = keyboard.Listener(on_press=on_press, suppress=True)
        
        self.mouse_listener.start()
        self.keyboard_listener.start()
    
    def _unblock_input(self):
        """Unblock keyboard and mouse input"""
        if self.mouse_listener:
            self.mouse_listener.stop()
            self.mouse_listener = None
        
        if self.keyboard_listener:
            self.keyboard_listener.stop()
            self.keyboard_listener = None
    
    def is_locked(self):
        """Check if screen is currently locked"""
        return self.locked


if __name__ == "__main__":
    # Test screen lock
    import time
    
    locker = ScreenLock()
    print("Locking screen in 3 seconds...")
    time.sleep(3)
    
    locker.lock("Testing screen lock - will unlock in 5 seconds")
    print("Screen locked")
    
    time.sleep(5)
    locker.unlock()
    print("Screen unlocked")
