"""
Windows Service for iProject Agent
"""
import win32serviceutil
import win32service
import win32event
import servicemanager
import socket
import sys
import os
import asyncio
import logging
from pathlib import Path

# Add src directory to path
sys.path.insert(0, str(Path(__file__).parent))

from websocket_client import WebSocketClient

# Configure logging
log_path = Path(__file__).parent.parent / "logs"
log_path.mkdir(exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_path / "agent_service.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class iProjectAgentService(win32serviceutil.ServiceFramework):
    _svc_name_ = "iProjectAgent"
    _svc_display_name_ = "iProject Agent"
    _svc_description_ = "School Computer Monitoring & Control Agent"
    
    def __init__(self, args):
        win32serviceutil.ServiceFramework.__init__(self, args)
        self.stop_event = win32event.CreateEvent(None, 0, 0, None)
        self.running = True
        self.client = None
        socket.setdefaulttimeout(60)
    
    def SvcStop(self):
        """Stop the service"""
        logger.info("Service stop requested")
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
        win32event.SetEvent(self.stop_event)
        self.running = False
        
        if self.client:
            self.client.stop()
    
    def SvcDoRun(self):
        """Run the service"""
        logger.info("iProject Agent service starting...")
        servicemanager.LogMsg(
            servicemanager.EVENTLOG_INFORMATION_TYPE,
            servicemanager.PYS_SERVICE_STARTED,
            (self._svc_name_, '')
        )
        
        try:
            self.main()
        except Exception as e:
            logger.error(f"Service error: {e}", exc_info=True)
            servicemanager.LogErrorMsg(f"Service error: {e}")
    
    def main(self):
        """Main service logic"""
        logger.info("Starting WebSocket client...")
        
        # Create WebSocket client
        self.client = WebSocketClient()
        
        # Run the async client in a new event loop
        try:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            # Run until service is stopped
            while self.running:
                try:
                    # Check if stop requested
                    if win32event.WaitForSingleObject(self.stop_event, 100) == win32event.WAIT_OBJECT_0:
                        logger.info("Stop event received")
                        break
                    
                    # Run client for a short duration
                    loop.run_until_complete(asyncio.wait_for(
                        self.client.run(),
                        timeout=1.0
                    ))
                    
                except asyncio.TimeoutError:
                    # Timeout is expected, continue loop
                    pass
                except Exception as e:
                    logger.error(f"Client error: {e}", exc_info=True)
                    # Wait before retrying
                    import time
                    time.sleep(5)
        
        finally:
            logger.info("Closing event loop...")
            loop.close()
            logger.info("iProject Agent service stopped")


if __name__ == '__main__':
    if len(sys.argv) == 1:
        servicemanager.Initialize()
        servicemanager.PrepareToHostSingle(iProjectAgentService)
        servicemanager.StartServiceCtrlDispatcher()
    else:
        win32serviceutil.HandleCommandLine(iProjectAgentService)
