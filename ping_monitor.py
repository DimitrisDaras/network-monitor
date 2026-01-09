import subprocess
import platform
import time
import re
from datetime import datetime

def ping_host(host):
    """Ping a host and return response time in ms, or None if failed"""
    param = '-n' if platform.system().lower() == 'windows' else '-c'
    command = ['ping', param, '1', '-w', '1000', host]
    
    try:
        output = subprocess.run(command, capture_output=True, text=True, timeout=2)
        
        if output.returncode == 0:
            # Parse ping time from output
            if platform.system().lower() == 'windows':
                match = re.search(r'time[=<](\d+)ms', output.stdout)
            else:
                match = re.search(r'time=(\d+\.?\d*)', output.stdout)
            
            if match:
                return float(match.group(1))
        return None
    except:
        return None

def monitor_connections():
    """Monitor key servers continuously"""
    hosts = {
        '8.8.8.8': 'Google DNS',
        '1.1.1.1': 'Cloudflare DNS',
        '208.67.222.222': 'OpenDNS',
    }
    
    print("Starting ping monitor... (Press Ctrl+C to stop)")
    print("-" * 70)
    
    try:
        while True:
            timestamp = datetime.now().strftime('%H:%M:%S')
            print(f"\n[{timestamp}]")
            
            for host, name in hosts.items():
                ping_time = ping_host(host)
                
                if ping_time is not None:
                    status = "✓" if ping_time < 50 else "⚠"
                    print(f"  {status} {name:<20} ({host:<15}) - {ping_time:.1f}ms")
                else:
                    print(f"  ✗ {name:<20} ({host:<15}) - TIMEOUT")
            
            time.sleep(5)  # Check every 5 seconds
            
    except KeyboardInterrupt:
        print("\n\nMonitoring stopped.")

if __name__ == "__main__":
    monitor_connections()