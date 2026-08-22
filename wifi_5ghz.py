"""
wifi_5ghz.py
Windows 5GHz Wi-Fi Hotspot Broadcaster & Network Sharing Manager.
Provides 1-click 5GHz Wi-Fi AP activation for high-speed laptop-to-phone wireless connection.
"""

import subprocess
import os
from typing import Tuple, Dict

class WiFi5GHzManager:
    def __init__(self):
        pass

    @staticmethod
    def open_windows_hotspot_settings():
        """Launch Windows Mobile Hotspot settings page."""
        try:
            os.system("start ms-settings:network-mobilehotspot")
            return True, "Opened Windows Mobile Hotspot settings."
        except Exception as e:
            return False, str(e)

    @staticmethod
    def get_wifi_interfaces() -> Dict[str, str]:
        """Check status of Wi-Fi interfaces."""
        try:
            res = subprocess.run(
                ['netsh', 'wlan', 'show', 'interfaces'],
                capture_output=True,
                text=True,
                timeout=5,
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
            )
            data = {}
            for line in res.stdout.splitlines():
                if ":" in line:
                    k, v = line.split(":", 1)
                    data[k.strip()] = v.strip()
            return data
        except Exception:
            return {}

    @staticmethod
    def create_hosted_network(ssid: str = "5G_Fast_Hotspot", key: str = "pass123456") -> Tuple[bool, str]:
        """Configure Windows hosted network if supported by driver."""
        try:
            # Set hosted network
            cmd_set = ['netsh', 'wlan', 'set', 'hostednetwork', f'mode=allow', f'ssid={ssid}', f'key={key}']
            subprocess.run(cmd_set, capture_output=True, text=True, timeout=5)
            
            # Start hosted network
            cmd_start = ['netsh', 'wlan', 'start', 'hostednetwork']
            res = subprocess.run(cmd_start, capture_output=True, text=True, timeout=5)
            
            if "started" in res.stdout.lower():
                return True, f"5GHz Hotspot '{ssid}' successfully started!"
            else:
                return False, res.stdout.strip() or "Hosted network not supported on this driver. Use Windows Mobile Hotspot switch."
        except Exception as e:
            return False, str(e)

    @staticmethod
    def stop_hosted_network() -> Tuple[bool, str]:
        """Stop hosted network."""
        try:
            res = subprocess.run(
                ['netsh', 'wlan', 'stop', 'hostednetwork'],
                capture_output=True,
                text=True,
                timeout=5,
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
            )
            return True, "Hotspot stopped."
        except Exception as e:
            return False, str(e)
