"""
Screenshot capture module for iProject Agent
"""
import pyautogui
from PIL import Image
import io
import base64
from datetime import datetime


class ScreenshotCapture:
    def __init__(self, quality=60):
        self.quality = quality
        # Disable PyAutoGUI failsafe
        pyautogui.FAILSAFE = False
    
    def capture(self):
        """
        Capture a screenshot and return as base64 encoded JPEG
        
        Returns:
            tuple: (base64_string, timestamp)
        """
        try:
            # Capture screenshot
            screenshot = pyautogui.screenshot()
            
            # Convert to RGB (in case it's RGBA)
            if screenshot.mode in ('RGBA', 'LA', 'P'):
                screenshot = screenshot.convert('RGB')
            
            # Compress to JPEG
            output = io.BytesIO()
            screenshot.save(output, format='JPEG', quality=self.quality, optimize=True)
            output.seek(0)
            
            # Encode to base64
            base64_data = base64.b64encode(output.read()).decode('utf-8')
            
            timestamp = datetime.utcnow().isoformat()
            
            return base64_data, timestamp
            
        except Exception as e:
            raise Exception(f"Failed to capture screenshot: {str(e)}")
    
    def get_screen_size(self):
        """Get screen dimensions"""
        return pyautogui.size()


if __name__ == "__main__":
    # Test screenshot capture
    capture = ScreenshotCapture()
    try:
        data, timestamp = capture.capture()
        print(f"Screenshot captured at {timestamp}")
        print(f"Data size: {len(data)} chars")
    except Exception as e:
        print(f"Error: {e}")
