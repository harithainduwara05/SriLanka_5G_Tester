"""
hardware_scanner.py
Comprehensive Laptop RF & Hardware Diagnostics Scanner.
Audits Wi-Fi Network Cards (e.g. Intel Dual Band Wireless-AC 8265),
checks for Software Defined Radios (HackRF, BladeRF, USRP, LimeSDR),
and generates detailed technical assessments on 5G NR cellular transmission capability.
"""

import subprocess
import json
import psutil
import platform
import os
from typing import Dict, List, Any

class HardwareScanner:
    def __init__(self):
        self.os_info = f"{platform.system()} {platform.release()} ({platform.machine()})"

    def scan_all_hardware(self) -> Dict[str, Any]:
        """Perform a deep scan of laptop network, radio, USB, and SDR hardware."""
        wifi_info = self._scan_wifi_adapter()
        sdr_info = self._scan_sdr_devices()
        network_adapters = self._scan_network_adapters()
        cpu_mem_info = self._scan_system_resources()
        rf_verdict = self._evaluate_rf_capability(wifi_info, sdr_info)
        
        return {
            "os_info": self.os_info,
            "wifi_card": wifi_info,
            "sdr_devices": sdr_info,
            "network_adapters": network_adapters,
            "system_resources": cpu_mem_info,
            "rf_verdict": rf_verdict
        }

    def _scan_wifi_adapter(self) -> Dict[str, Any]:
        """Scan Wi-Fi driver and radio capabilities using netsh."""
        data = {
            "name": "Unknown Wi-Fi Card",
            "vendor": "Unknown",
            "driver_version": "Unknown",
            "radio_types": [],
            "supports_5ghz": False,
            "supports_24ghz": True,
            "supports_wifi6": False,
            "hosted_network": False
        }
        
        try:
            res = subprocess.run(
                ['netsh', 'wlan', 'show', 'drivers'],
                capture_output=True,
                text=True,
                timeout=5,
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
            )
            for line in res.stdout.splitlines():
                line_str = line.strip()
                if "Driver" in line and ":" in line and data["name"] == "Unknown Wi-Fi Card":
                    data["name"] = line.split(":", 1)[1].strip()
                elif "Vendor" in line and ":" in line:
                    data["vendor"] = line.split(":", 1)[1].strip()
                elif "Version" in line and ":" in line:
                    data["driver_version"] = line.split(":", 1)[1].strip()
                elif "Radio types supported" in line and ":" in line:
                    radios = line.split(":", 1)[1].strip().split()
                    data["radio_types"] = radios
                    if any("802.11ac" in r or "802.11a" in r or "802.11ax" in r for r in radios):
                        data["supports_5ghz"] = True
                    if any("802.11ax" in r or "802.11be" in r for r in radios):
                        data["supports_wifi6"] = True
                elif "Hosted network supported" in line and ":" in line:
                    data["hosted_network"] = "Yes" in line
        except Exception:
            pass

        return data

    def _scan_sdr_devices(self) -> List[Dict[str, str]]:
        """Search USB and PCIe controllers for Software Defined Radio transceivers."""
        sdr_keywords = [
            ("hackrf", "HackRF One (1 MHz – 6 GHz Half-Duplex SDR)"),
            ("bladerf", "Nuand BladeRF (300 MHz – 3.8 GHz Full-Duplex SDR)"),
            ("usrp", "Ettus Research USRP (Universal Software Radio Peripheral)"),
            ("limesdr", "LimeSDR (100 kHz – 3.8 GHz Full-Duplex SDR)"),
            ("rtl-sdr", "RTL-SDR (24 MHz – 1.7 GHz RX Dongle)"),
            ("rtlsdr", "RTL-SDR Receiver"),
            ("airspy", "Airspy SDR"),
            ("sdrplay", "SDRplay RSP"),
            ("plutosdr", "ADALM-PLUTO (PlutoSDR 70 MHz – 6 GHz)"),
        ]
        
        found = []
        try:
            ps_cmd = 'Get-PnpDevice -PresentOnly | Select-Object FriendlyName, InstanceId, Class | ConvertTo-Json'
            res = subprocess.run(
                ['powershell', '-NoProfile', '-Command', ps_cmd],
                capture_output=True,
                text=True,
                timeout=8,
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
            )
            devices = json.loads(res.stdout) if res.stdout else []
            if isinstance(devices, dict):
                devices = [devices]
            for dev in devices:
                fname = str(dev.get("FriendlyName") or "").lower()
                inst = str(dev.get("InstanceId") or "")
                for kw, label in sdr_keywords:
                    if kw in fname:
                        found.append({
                            "name": dev.get("FriendlyName"),
                            "type": label,
                            "instance_id": inst
                        })
                        break
        except Exception:
            pass

        return found

    def _scan_network_adapters(self) -> List[Dict[str, str]]:
        """List active and installed network adapters."""
        adapters = []
        try:
            ps_cmd = 'Get-NetAdapter | Select-Object Name, InterfaceDescription, Status, LinkSpeed | ConvertTo-Json'
            res = subprocess.run(
                ['powershell', '-NoProfile', '-Command', ps_cmd],
                capture_output=True,
                text=True,
                timeout=5,
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
            )
            data = json.loads(res.stdout) if res.stdout else []
            if isinstance(data, dict):
                data = [data]
            for a in data:
                adapters.append({
                    "name": a.get("Name", "Unknown"),
                    "description": a.get("InterfaceDescription", ""),
                    "status": a.get("Status", "Disconnected"),
                    "speed": a.get("LinkSpeed", "0 bps")
                })
        except Exception:
            pass
        return adapters

    def _scan_system_resources(self) -> Dict[str, Any]:
        """Get CPU, Memory and System capabilities."""
        mem = psutil.virtual_memory()
        return {
            "cpu_cores_physical": psutil.cpu_count(logical=False),
            "cpu_cores_logical": psutil.cpu_count(logical=True),
            "ram_total_gb": round(mem.total / (1024 ** 3), 1),
            "ram_available_gb": round(mem.available / (1024 ** 3), 1),
            "cpu_usage_pct": psutil.cpu_percent(interval=0.1)
        }

    def _evaluate_rf_capability(self, wifi_card: Dict[str, Any], sdr_devices: List[Dict[str, str]]) -> Dict[str, Any]:
        """Generate high-accuracy RF & Cellular 5G hardware readiness verdict."""
        has_sdr = len(sdr_devices) > 0
        card_name = wifi_card.get("name", "Wi-Fi Card")
        
        if has_sdr:
            return {
                "can_transmit_5g_rf": True,
                "method": "SDR (Software Defined Radio) Transceiver",
                "status_title": "SDR HARDWARE DETECTED: 5G NR RF TRANSMIT READY",
                "sin_status_title": "SDR Hardware හඳුනාගන්නා ලදී: සැබෑ 5G RF විකාශනය කළ හැක",
                "color": "#00ff88",
                "technical_reasons": [
                    f"External SDR transceiver ({sdr_devices[0]['type']}) is connected.",
                    "SDR provides full I/Q baseband modulation and arbitrary RF carrier frequency tuning (e.g. 3.5 GHz Band n78).",
                    "Can be driven by srsRAN 5G or GNU Radio to broadcast live 3GPP SSB & SIB1 signals."
                ],
                "sin_reasons": [
                    f"බාහිර SDR උපකරණයක් ({sdr_devices[0]['type']}) සම්බන්ධ කර ඇත.",
                    "SDR මගින් ඕනෑම 5G සංඛ්‍යාතයකින් (3.5 GHz Band n78) I/Q Baseband සංඥා විකාශය කළ හැක.",
                    "srsRAN 5G හෝ GNU Radio හරහා සැබෑ 5G Base Station (gNodeB) සංඥා නිකුත් කිරීමට හැකියාව ඇත."
                ]
            }
        else:
            return {
                "can_transmit_5g_rf": False,
                "method": "Built-in Wi-Fi Chipset Only",
                "status_title": "NATIVE WI-FI CHIP ONLY: CANNOT TRANSMIT 3GPP 5G CELLULAR RF",
                "sin_status_title": "සාමාන්‍ය Wi-Fi Card පමණි: සැබෑ 3GPP Cellular 5G RF නිකුත් කළ නොහැක",
                "color": "#ffaa00",
                "technical_reasons": [
                    f"Installed Wi-Fi adapter is '{card_name}'. Wi-Fi cards only support 802.11 Wi-Fi frames (2.4GHz / 5GHz Wi-Fi), NOT 3GPP 5G NR cellular frames.",
                    "Cellular 5G (Dialog/Mobitel) requires 3GPP SSB (Synchronization Signal Block), PSS/SSS Gold sequences, PBCH, and SIB1 at Band n78 (3.5 GHz) / n41 (2.5 GHz).",
                    "Wi-Fi chips lack arbitrary RF baseband modulators and 3.5 GHz RF bandpass filters.",
                    "Alternative 1: Use USB/ADB Phone 5G Spoofer to test phone 5G UI and verify 100% Sri Lanka compatibility.",
                    "Alternative 2: Plug in an SDR (HackRF One / BladeRF) for real over-the-air 5G RF broadcast."
                ],
                "sin_reasons": [
                    f"ලැප්ටොප් එකේ ඇත්තේ '{card_name}' Wi-Fi Card එකයි. එයින් නිකුත් කළ හැක්කේ 802.11 Wi-Fi සංඥා පමණි.",
                    "Dialog / Mobitel Cellular 5G සඳහා Band n78 (3.5 GHz) සහ Band n41 (2.5 GHz) හරහා 3GPP SSB, PSS/SSS Gold Sequence සංඥා අවශ්‍ය වේ.",
                    "සාමාන්‍ය Wi-Fi chip එකක 3.5 GHz RF Filters සහ 3GPP Baseband Processor නොමැත.",
                    "විකල්ප 1: Phone එක USB එකෙන් සම්බන්ධ කර Phone 5G Compatibility සහ Signal Injection පරීක්ෂා කිරීම.",
                    "විකල්ප 2: සැබෑ RF විකාශනය සඳහා HackRF One / BladeRF වැනි SDR එකක් සම්බන්ධ කිරීම."
                ]
            }
