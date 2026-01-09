from flask import Flask, render_template, jsonify
import scanner
import threading
import time
from datetime import datetime
from ping_monitor import ping_host

app = Flask(__name__)

# Global data storage
network_data = {
    'devices': [],
    'last_scan': None
}

ping_data = {
    'history': [],  # Store last 50 pings
    'hosts': {
        '8.8.8.8': 'Google DNS',
        '1.1.1.1': 'Cloudflare DNS',
    }
}

def background_scanner():
    """Scan network every 60 seconds"""
    while True:
        try:
            local_ip = scanner.get_local_ip()
            network_base = '.'.join(local_ip.split('.')[:-1])
            scanner.ping_sweep(network_base)
            time.sleep(3)
            devices = scanner.scan_network_windows(network_base)
            
            network_data['devices'] = devices
            network_data['last_scan'] = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        except Exception as e:
            print(f"Scanner error: {e}")
        
        time.sleep(60)  # Scan every minute

def background_ping():
    """Ping hosts every 10 seconds"""
    while True:
        try:
            timestamp = datetime.now().strftime('%H:%M:%S')
            ping_results = {}
            
            for host, name in ping_data['hosts'].items():
                ping_time = ping_host(host)
                ping_results[host] = {
                    'name': name,
                    'time': ping_time if ping_time else 'timeout',
                    'timestamp': timestamp
                }
            
            # Keep only last 50 entries
            ping_data['history'].append({
                'timestamp': timestamp,
                'results': ping_results
            })
            
            if len(ping_data['history']) > 50:
                ping_data['history'].pop(0)
                
        except Exception as e:
            print(f"Ping error: {e}")
        
        time.sleep(10)  # Ping every 10 seconds

@app.route('/')
def index():
    """Main dashboard page"""
    return render_template('index.html')

@app.route('/api/devices')
def api_devices():
    """API endpoint for device list"""
    return jsonify(network_data)

@app.route('/api/ping')
def api_ping():
    """API endpoint for ping data"""
    return jsonify(ping_data)

if __name__ == '__main__':
    # Start background threads
    scanner_thread = threading.Thread(target=background_scanner, daemon=True)
    ping_thread = threading.Thread(target=background_ping, daemon=True)
    
    scanner_thread.start()
    ping_thread.start()
    
    # Give threads time to collect initial data
    print("Starting background services...")
    time.sleep(5)
    
    print("\n" + "="*50)
    print("Dashboard running at: http://localhost:5000")
    print("Press Ctrl+C to stop")
    print("="*50 + "\n")
    
    # Start Flask app
    app.run(debug=True, use_reloader=False)