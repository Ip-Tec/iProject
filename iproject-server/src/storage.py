"""
Screenshot storage handler
"""
import os
import base64
import aiofiles
from datetime import datetime
from typing import Tuple
from pathlib import Path
from PIL import Image
import io
from .config import settings


class StorageManager:
    def __init__(self):
        self.storage_path = Path(settings.SCREENSHOT_STORAGE_PATH)
        self.storage_path.mkdir(parents=True, exist_ok=True)
    
    async def save_screenshot(
        self,
        machine_name: str,
        screenshot_b64: str,
        timestamp: datetime
    ) -> Tuple[str, int]:
        """
        Save a base64 encoded screenshot to disk
        
        Returns:
            Tuple of (file_path, file_size_bytes)
        """
        try:
            # Decode base64
            image_data = base64.b64decode(screenshot_b64)
            
            # Verify it's a valid image and get size
            image = Image.open(io.BytesIO(image_data))
            
            # Compress if needed (convert to JPEG with quality 60)
            output = io.BytesIO()
            if image.mode in ('RGBA', 'LA', 'P'):
                # Convert to RGB for JPEG
                image = image.convert('RGB')
            image.save(output, format='JPEG', quality=60, optimize=True)
            compressed_data = output.getvalue()
            
            # Create directory structure: YYYY/MM/DD/
            date_path = self.storage_path / timestamp.strftime("%Y/%m/%d")
            date_path.mkdir(parents=True, exist_ok=True)
            
            # Generate filename: machine_name_HHMMSS_microseconds.jpg
            filename = f"{machine_name}_{timestamp.strftime('%H%M%S')}_{timestamp.microsecond}.jpg"
            file_path = date_path / filename
            
            # Save to disk
            async with aiofiles.open(file_path, 'wb') as f:
                await f.write(compressed_data)
            
            # Return relative path and file size
            relative_path = str(file_path.relative_to(self.storage_path))
            file_size = len(compressed_data)
            
            return relative_path, file_size
            
        except Exception as e:
            raise ValueError(f"Failed to save screenshot: {str(e)}")
    
    def get_screenshot_path(self, relative_path: str) -> Path:
        """Get absolute path for a screenshot"""
        return self.storage_path / relative_path
    
    async def delete_screenshot(self, relative_path: str) -> bool:
        """Delete a screenshot file"""
        try:
            file_path = self.get_screenshot_path(relative_path)
            if file_path.exists():
                os.remove(file_path)
                return True
            return False
        except Exception:
            return False
    
    async def cleanup_old_screenshots(self, days: int = None):
        """Delete screenshots older than specified days"""
        if days is None:
            days = settings.SCREENSHOT_RETENTION_DAYS
        
        cutoff_date = datetime.now() - timedelta(days=days)
        deleted_count = 0
        
        # Walk through directory structure
        for root, dirs, files in os.walk(self.storage_path):
            for file in files:
                file_path = Path(root) / file
                if file_path.stat().st_mtime < cutoff_date.timestamp():
                    try:
                        os.remove(file_path)
                        deleted_count += 1
                    except Exception:
                        pass
        
        return deleted_count


# Global storage manager instance
storage_manager = StorageManager()
