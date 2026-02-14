"""
Installer for iProject Agent Windows Service
Run as Administrator
"""
import os
import sys
import win32serviceutil
import subprocess
import json
import shutil
from pathlib import Path


def is_admin():
    """Check if running with administrator privileges"""
    try:
        import ctypes
        return ctypes.windll.shell32.IsUserAnAdmin() != 0
    except:
        return False


def install_dependencies():
    """Install Python dependencies"""
    print("Installing dependencies...")
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("✓ Dependencies installed successfully")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Failed to install dependencies: {e}")
        return False


def create_config():
    """Create configuration file"""
    config_path = Path("agent_config.json")
    
    if config_path.exists():
        print(f"✓ Configuration file already exists: {config_path}")
        return True
    
    print("\n=== Agent Configuration ===")
    server_url = input("Enter server URL (e.g., wss://192.168.1.100:8001): ").strip()
    machine_name = input(f"Enter machine name [default: {os.environ.get('COMPUTERNAME', 'UNKNOWN')}]: ").strip()
    
    if not machine_name:
        machine_name = os.environ.get('COMPUTERNAME', 'UNKNOWN')
    
    config = {
        "server_url": server_url or "wss://localhost:8001",
        "machine_name": machine_name,
        "screenshot_interval": 5,
        "reconnect_attempts": 10,
        "reconnect_delay": 5,
        "compression_quality": 60,
        "enable_student_login": False
    }
    
    with open(config_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"✓ Configuration file created: {config_path}")
    return True


def install_service():
    """Install the Windows service"""
    print("\nInstalling iProject Agent service...")
    
    try:
        service_path = str(Path(__file__).parent / "src" / "agent_service.py")
        
        # Install service
        win32serviceutil.InstallService(
            pythonClassString=f"{service_path}::iProjectAgentService",
            serviceName="iProjectAgent",
            displayName="iProject Agent",
            description="School Computer Monitoring & Control Agent",
            startType=win32serviceutil.SERVICE_AUTO_START
        )
        
        print("✓ Service installed successfully")
        
        # Configure service recovery (restart on failure)
        subprocess.run([
            "sc", "failure", "iProjectAgent",
            "reset=", "86400",  # Reset failure count after 1 day
            "actions=", "restart/5000/restart/10000/restart/30000"  # Restart after 5s, 10s, 30s
        ], check=True)
        
        print("✓ Service recovery configured")
        return True
        
    except Exception as e:
        print(f"✗ Failed to install service: {e}")
        return False


def start_service():
    """Start the service"""
    print("\nStarting iProject Agent service...")
    
    try:
        win32serviceutil.StartService("iProjectAgent")
        print("✓ Service started successfully")
        print("\nService is now running in the background.")
        print("Use 'services.msc' to manage the service.")
        return True
    except Exception as e:
        print(f"✗ Failed to start service: {e}")
        print("You can start it manually from services.msc")
        return False


def uninstall_service():
    """Uninstall the service"""
    print("\nUninstalling iProject Agent service...")
    
    try:
        # Stop service first
        try:
            win32serviceutil.StopService("iProjectAgent")
            print("✓ Service stopped")
        except:
            pass
        
        # Uninstall service
        win32serviceutil.RemoveService("iProjectAgent")
        print("✓ Service uninstalled successfully")
        return True
        
    except Exception as e:
        print(f"✗ Failed to uninstall service: {e}")
        return False


def main():
    """Main installer"""
    print("="*50)
    print("iProject Agent Installer")
    print("="*50)
    
    if not is_admin():
        print("\n✗ ERROR: This installer requires administrator privileges")
        print("Please run as Administrator")
        sys.exit(1)
    
    print("\nOptions:")
    print("1. Install agent")
    print("2. Uninstall agent")
    print("3. Reinstall agent")
    print("4. Exit")
    
    choice = input("\nEnter choice (1-4): ").strip()
    
    if choice == "1":
        # Install
        if not install_dependencies():
            return
        
        if not create_config():
            return
        
        if install_service():
            start_service()
            print("\n✓ Installation complete!")
    
    elif choice == "2":
        # Uninstall
        if uninstall_service():
            print("\n✓ Uninstallation complete!")
    
    elif choice == "3":
        # Reinstall
        print("\nReinstalling agent...")
        uninstall_service()
        
        if not install_dependencies():
            return
        
        if not create_config():
            return
        
        if install_service():
            start_service()
            print("\n✓ Reinstallation complete!")
    
    elif choice == "4":
        print("\nExiting installer")
    
    else:
        print("\n✗ Invalid choice")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nInstallation cancelled")
    except Exception as e:
        print(f"\n✗ Unexpected error: {e}")
        import traceback
        traceback.print_exc()
    
    input("\nPress Enter to exit...")
