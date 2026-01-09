import socket
import subprocess
import re
import platform

def get_local_ip():
    """Get the local IP address of this machine"""
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(('8.8.8.8', 80))
        local_ip = s.getsockname()[0]
    except Exception:
        local_ip = '127.0.0.1'
    finally:
        s.close()
    return local_ip

def get_hostname(ip):
    """Try to get hostname for IP address"""
    try:
        hostname = socket.gethostbyaddr(ip)[0]
        return hostname
    except:
        return "Unknown"

def scan_network_windows(network_base):
    """Scan network using Windows arp command"""
    print(f"Scanning network: {network_base}.0/24")
    
    devices = []
    
    try:
        result = subprocess.run(['arp', '-a'], capture_output=True, text=True)
        arp_output = result.stdout
        
        for line in arp_output.split('\n'):
            if network_base in line:
                match = re.search(r'(\d+\.\d+\.\d+\.\d+)\s+([0-9a-fA-F-]+)', line)
                if match:
                    ip = match.group(1)
                    mac = match.group(2)
                    if mac != 'ff-ff-ff-ff-ff-ff' and not mac.startswith('01-00'):
                        # Get hostname
                        hostname = get_hostname(ip)
                        
                        devices.append({
                            'ip': ip,
                            'mac': mac,
                            'hostname': hostname
                        })
    except Exception as e:
        print(f"Error scanning: {e}")
    
    return devices

def ping_sweep(network_base):
    """Ping all IPs in range to populate ARP cache"""
    print("Pinging devices to discover them...")
    
    for i in range(1, 255):
        ip = f"{network_base}.{i}"
        subprocess.Popen(
            ['ping', '-n', '1', '-w', '100', ip],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL
        )

if __name__ == "__main__":
    local_ip = get_local_ip()
    print(f"Your IP: {local_ip}")
    
    network_base = '.'.join(local_ip.split('.')[:-1])
    
    ping_sweep(network_base)
    
    print("Waiting for responses...")
    import time
    time.sleep(3)
    
    devices = scan_network_windows(network_base)
    
    print(f"\nFound {len(devices)} devices:")
    print("-" * 70)
    print(f"{'IP Address':<16} {'MAC Address':<20} {'Hostname':<30}")
    print("-" * 70)
    for device in devices:
        print(f"{device['ip']:<16} {device['mac']:<20} {device['hostname']:<30}")