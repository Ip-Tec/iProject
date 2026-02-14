"""
WebSocket client for iProject Agent
"""
import asyncio
import websockets
import json
import logging
from datetime import datetime
from .config_handler import config
from .screenshot_capture import ScreenshotCapture
from .window_tracker import WindowTracker
from .browser_url_detector import BrowserURLDetector
from .screen_lock import ScreenLock
from .network_control import NetworkControl

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class WebSocketClient:
    def __init__(self):
        self.server_url = config.get('server_url')
        self.machine_name = config.get('machine_name')
        self.screenshot_interval = config.get('screenshot_interval', 5)
        self.reconnect_attempts = config.get('reconnect_attempts', 10)
        self.reconnect_delay = config.get('reconnect_delay', 5)
        
        # Components
        self.screenshot_capture = ScreenshotCapture(quality=config.get('compression_quality', 60))
        self.window_tracker = WindowTracker()
        self.url_detector = BrowserURLDetector()
        self.screen_lock = ScreenLock()
        self.network_control = NetworkControl()
        
        # State
        self.websocket = None
        self.running = False
        self.connected = False
    
    async def connect(self):
        """Connect to the server with auto-reconnect"""
        attempt = 0
        
        while self.running and attempt < self.reconnect_attempts:
            try:
                logger.info(f"Connecting to {self.server_url}/ws/agent/{self.machine_name}...")
                
                # Connect with SSL (may need to disable verification for self-signed certs)
                self.websocket = await websockets.connect(
                    f"{self.server_url}/ws/agent/{self.machine_name}",
                    ssl=True,  # For production, configure proper SSL verification
                    ping_interval=30,
                    ping_timeout=10
                )
                
                self.connected = True
                logger.info("Connected to server")
                
                return True
                
            except Exception as e:
                attempt += 1
                logger.error(f"Connection failed (attempt {attempt}/{self.reconnect_attempts}): {e}")
                
                if attempt < self.reconnect_attempts:
                    await asyncio.sleep(self.reconnect_delay)
                else:
                    logger.error("Max reconnection attempts reached")
                    return False
        
        return False
    
    async def send_screenshot(self):
        """Capture and send a screenshot"""
        try:
            # Capture screenshot
            screenshot_b64, timestamp = self.screenshot_capture.capture()
            
            # Get window info
            window_info = self.window_tracker.get_window_info()
            
            # Get browser URL if applicable
            active_url = self.url_detector.get_active_url(
                window_info['title'],
                window_info['process']
            )
            
            # Prepare payload
            payload = {
                "type": "screenshot",
                "machine_name": self.machine_name,
                "timestamp": timestamp,
                "window_title": window_info['title'],
                "active_url": active_url,
                "screenshot_b64": screenshot_b64
            }
            
            # Send to server
            await self.websocket.send(json.dumps(payload))
            
        except Exception as e:
            logger.error(f"Failed to send screenshot: {e}")
    
    async def handle_command(self, command_data):
        """Handle a command from the server"""
        try:
            command = command_data.get('command')
            parameters = command_data.get('parameters', {})
            
            logger.info(f"Received command: {command}")
            
            if command == 'lock':
                message = parameters.get('message', 'Screen locked by teacher')
                self.screen_lock.lock(message)
            
            elif command == 'unlock':
                self.screen_lock.unlock()
            
            elif command == 'message':
                message = parameters.get('message', '')
                # For now, just lock with the message
                # In a full implementation, this would show a separate message dialog
                self.screen_lock.lock(message)
            
            elif command == 'network_disable':
                if self.network_control.is_admin():
                    self.network_control.disable_network()
                else:
                    logger.error("Cannot disable network: No admin privileges")
            
            elif command == 'network_enable':
                if self.network_control.is_admin():
                    self.network_control.enable_network()
                else:
                    logger.error("Cannot enable network: No admin privileges")
            
            else:
                logger.warning(f"Unknown command: {command}")
        
        except Exception as e:
            logger.error(f"Error handling command: {e}")
    
    async def listen_for_commands(self):
        """Listen for commands from the server"""
        try:
            async for message in self.websocket:
                data = json.loads(message)
                
                if data.get('type') == 'command':
                    await self.handle_command(data)
        
        except websockets.exceptions.ConnectionClosed:
            logger.warning("Connection closed by server")
            self.connected = False
        except Exception as e:
            logger.error(f"Error in command listener: {e}")
            self.connected = False
    
    async def screenshot_loop(self):
        """Periodically send screenshots"""
        while self.running and self.connected:
            try:
                await self.send_screenshot()
                await asyncio.sleep(self.screenshot_interval)
            except Exception as e:
                logger.error(f"Error in screenshot loop: {e}")
                await asyncio.sleep(self.screenshot_interval)
    
    async def heartbeat_loop(self):
        """Send periodic heartbeat"""
        while self.running and self.connected:
            try:
                heartbeat = {
                    "type": "heartbeat",
                    "timestamp": datetime.utcnow().isoformat()
                }
                await self.websocket.send(json.dumps(heartbeat))
                await asyncio.sleep(30)  # Heartbeat every 30 seconds
            except Exception as e:
                logger.error(f"Error in heartbeat: {e}")
                self.connected = False
                break
    
    async def run(self):
        """Main run loop"""
        self.running = True
        
        while self.running:
            # Connect to server
            if await self.connect():
                # Run screenshot, command listener, and heartbeat concurrently
                try:
                    await asyncio.gather(
                        self.screenshot_loop(),
                        self.listen_for_commands(),
                        self.heartbeat_loop()
                    )
                except Exception as e:
                    logger.error(f"Error in main loop: {e}")
                
                # Connection lost, try to reconnect
                self.connected = False
                logger.info(f"Reconnecting in {self.reconnect_delay} seconds...")
                await asyncio.sleep(self.reconnect_delay)
            else:
                # Failed to connect
                logger.error("Failed to connect to server. Retrying...")
                await asyncio.sleep(self.reconnect_delay)
    
    def stop(self):
        """Stop the client"""
        self.running = False
        if self.websocket:
            asyncio.create_task(self.websocket.close())


if __name__ == "__main__":
    # Test the WebSocket client
    client = WebSocketClient()
    try:
        asyncio.run(client.run())
    except KeyboardInterrupt:
        logger.info("Shutting down...")
        client.stop()
