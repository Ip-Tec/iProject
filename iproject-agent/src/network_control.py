"""
Network control module for iProject Agent
Requires administrator privileges
"""
import subprocess
import psutil


class NetworkControl:
    def __init__(self):
        self.disabled_adapters = []
    
    def get_network_adapters(self):
        """Get list of network adapters"""
        try:
            adapters = []
            stats = psutil.net_if_stats()
            for name, status in stats.items():
                adapters.append({
                    'name': name,
                    'is_up': status.isup
                })
            return adapters
        except Exception as e:
            raise Exception(f"Failed to get network adapters: {e}")
    
    def disable_network(self):
        """Disable all network adapters"""
        try:
            adapters = self.get_network_adapters()
            
            for adapter in adapters:
                if adapter['is_up']:
                    # Use netsh to disable adapter
                    cmd = f'netsh interface set interface "{adapter["name"]}" admin=disable'
                    result = subprocess.run(
                        cmd,
                        shell=True,
                        capture_output=True,
                        text=True
                    )
                    
                    if result.returncode == 0:
                        self.disabled_adapters.append(adapter['name'])
            
            return True
        except Exception as e:
            raise Exception(f"Failed to disable network: {e}")
    
    def enable_network(self):
        """Enable all previously disabled network adapters"""
        try:
            for adapter_name in self.disabled_adapters:
                # Use netsh to enable adapter
                cmd = f'netsh interface set interface "{adapter_name}" admin=enable'
                subprocess.run(
                    cmd,
                    shell=True,
                    capture_output=True,
                    text=True
                )
            
            self.disabled_adapters = []
            return True
        except Exception as e:
            raise Exception(f"Failed to enable network: {e}")
    
    def is_admin(self):
        """Check if running with administrator privileges"""
        try:
            import ctypes
            return ctypes.windll.shell32.IsUserAnAdmin() != 0
        except:
            return False


if __name__ == "__main__":
    # Test network control
    control = NetworkControl()
    
    if not control.is_admin():
        print("ERROR: This script requires administrator privileges")
        exit(1)
    
    print("Network adapters:")
    for adapter in control.get_network_adapters():
        print(f"  {adapter['name']}: {'UP' if adapter['is_up'] else 'DOWN'}")
