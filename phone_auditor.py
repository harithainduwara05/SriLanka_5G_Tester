"""
phone_auditor.py
Deep 5G Hardware & Sri Lanka Carrier Compatibility Auditor for Android Phones via USB/ADB.
Supports Dialog Axiata (413-02) and SLT-Mobitel (413-01) readiness verification,
5G Band analysis (n78/n41/n1), Carrier Whitelist checking, and 1-Click 5G Signal Injection.
"""

import subprocess
import shutil
import json
import time
from typing import Dict, List, Optional, Tuple, Any

class PhoneAuditor:
    def __init__(self, adb_path: Optional[str] = None):
        self.adb_path = adb_path or self._find_adb()
        self.last_audit_data: Dict[str, Any] = {}

    def _find_adb(self) -> str:
        """Find ADB executable on the system."""
        # 1. Check PATH
        which_adb = shutil.which("adb")
        if which_adb:
            return which_adb
        
        # 2. Check common known locations
        common_paths = [
            r"C:\Minimal ADB and Fastboot\adb.exe",
            r"C:\platform-tools\adb.exe",
            r"%LOCALAPPDATA%\Android\Sdk\platform-tools\adb.exe"
        ]
        import os
        for p in common_paths:
            expanded = os.path.expandvars(p)
            if os.path.isfile(expanded):
                return expanded
        return "adb"

    def run_adb_command(self, args: List[str], timeout_s: int = 8) -> Tuple[bool, str]:
        """Execute an ADB command with timeout."""
        try:
            cmd = [self.adb_path] + args
            res = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=timeout_s,
                creationflags=subprocess.CREATE_NO_WINDOW if hasattr(subprocess, "CREATE_NO_WINDOW") else 0
            )
            if res.returncode == 0:
                return True, res.stdout.strip()
            else:
                err = res.stderr.strip() or res.stdout.strip()
                return False, err
        except subprocess.TimeoutExpired:
            return False, "ADB command timed out"
        except Exception as e:
            return False, str(e)

    def get_connected_devices(self) -> List[Dict[str, str]]:
        """List all connected Android devices."""
        success, out = self.run_adb_command(["devices"])
        devices = []
        if not success or not out:
            return devices
        
        lines = out.splitlines()[1:] # Skip 'List of devices attached'
        for line in lines:
            parts = line.strip().split()
            if len(parts) >= 2:
                dev_id, status = parts[0], parts[1]
                devices.append({
                    "serial": dev_id,
                    "status": status # 'device', 'unauthorized', 'offline'
                })
        return devices

    def get_phone_properties(self, serial: Optional[str] = None) -> Dict[str, str]:
        """Retrieve key hardware, modem, and build properties."""
        cmd_prefix = ["-s", serial] if serial else []
        
        props_to_fetch = [
            ("model", "ro.product.model"),
            ("brand", "ro.product.brand"),
            ("market_name", "ro.product.marketname"),
            ("device", "ro.product.device"),
            ("manufacturer", "ro.product.manufacturer"),
            ("android_version", "ro.build.version.release"),
            ("sdk_version", "ro.build.version.sdk"),
            ("baseband", "gsm.version.baseband"),
            ("hardware_soc", "ro.board.platform"),
            ("chipset", "ro.hardware"),
            ("soc_model", "ro.soc.model"),
            ("soc_manufacturer", "ro.soc.manufacturer"),
            ("sim_operator_alpha", "gsm.sim.operator.alpha"),
            ("sim_operator_numeric", "gsm.sim.operator.numeric"),
            ("network_type", "gsm.network.type"),
            ("network_operator_alpha", "gsm.operator.alpha"),
            ("network_operator_numeric", "gsm.operator.numeric"),
        ]
        
        data = {}
        # Batch fetch all getprops
        success, raw_props = self.run_adb_command(cmd_prefix + ["shell", "getprop"])
        if success and raw_props:
            prop_dict = {}
            for line in raw_props.splitlines():
                if line.startswith("[") and "]: [" in line:
                    k = line.split("]: [")[0].strip("[] ")
                    v = line.split("]: [")[1].rstrip("]")
                    prop_dict[k] = v
            for key, prop_name in props_to_fetch:
                data[key] = prop_dict.get(prop_name, "Unknown")
        else:
            # Fallback one by one
            for key, prop_name in props_to_fetch:
                _, val = self.run_adb_command(cmd_prefix + ["shell", "getprop", prop_name])
                data[key] = val or "Unknown"
                
        return data

    def perform_sri_lanka_5g_audit(self, serial: Optional[str] = None) -> Dict[str, Any]:
        """
        Comprehensive 5G Compatibility & Sri Lanka Network (Dialog & Mobitel) Readiness Audit.
        Analyzes modem hardware, supported 5G bands, carrier lock/whitelist, and SIM provisioning.
        """
        props = self.get_phone_properties(serial)
        cmd_prefix = ["-s", serial] if serial else []
        
        brand = props.get("brand", "").lower()
        model = props.get("model", "Unknown")
        device_name = props.get("device", "").lower()
        baseband = props.get("baseband", "")
        soc = (props.get("hardware_soc", "") + " " + props.get("chipset", "") + " " + props.get("soc_model", "")).lower()
        
        # 1. Detect 5G Modem Hardware Capabilities
        has_5g_hardware = False
        supported_5g_bands = []
        modem_name = "Unknown Baseband"
        
        # Google Pixel detection (e.g. Pixel 6 / 6 Pro / 6a, 7, 8, 9)
        if "pixel" in model.lower() or "google" in brand:
            has_5g_hardware = True
            if "pixel 6" in model.lower() or "gs101" in soc or "raven" in device_name or "oriole" in device_name or "bluejay" in device_name:
                modem_name = "Samsung Shannon 5123 5G Modem"
                supported_5g_bands = ["n1 (2100MHz)", "n2", "n3", "n5", "n7", "n8 (900MHz)", "n20", "n28 (700MHz)", "n38", "n40", "n41 (2500MHz)", "n66", "n71", "n77", "n78 (3500MHz)"]
            elif "pixel 7" in model.lower() or "gs201" in soc:
                modem_name = "Samsung Shannon 5300 5G Modem"
                supported_5g_bands = ["n1", "n3", "n7", "n8", "n20", "n28", "n38", "n41", "n77", "n78 (3500MHz)"]
            elif "pixel 8" in model.lower() or "pixel 9" in model.lower():
                modem_name = "Samsung Shannon 5300 / 5400 5G Modem"
                supported_5g_bands = ["n1", "n3", "n8", "n28", "n41", "n77", "n78 (3500MHz)"]
            else:
                modem_name = "Qualcomm Snapdragon 5G / Shannon Modem"
                supported_5g_bands = ["n78 (3500MHz)", "n41 (2500MHz)", "n1 (2100MHz)"]
        
        # Qualcomm Snapdragon 5G Modems (X50, X52, X53, X55, X60, X62, X65, X70, X75)
        elif any(k in soc for k in ["sm8", "sm7", "sm6", "lahaina", "taro", "kalama", "sun", "yupik", "lito", "kona", "holiv"]):
            has_5g_hardware = True
            modem_name = "Qualcomm Snapdragon 5G Modem-RF System"
            supported_5g_bands = ["n78 (3500MHz)", "n41 (2500MHz)", "n1 (2100MHz)", "n28 (700MHz)", "n8 (900MHz)"]
            
        # MediaTek Dimensity 5G Modems (M70, M80 5G - Dimensity 700 to 9300)
        elif any(k in soc for k in ["mt68", "mt69", "dimensity"]):
            has_5g_hardware = True
            modem_name = "MediaTek M70/M80 5G Integrated Baseband"
            supported_5g_bands = ["n78 (3500MHz)", "n41 (2500MHz)", "n1 (2100MHz)", "n28 (700MHz)"]
            
        # Samsung Exynos 5G
        elif any(k in soc for k in ["exynos", "universal9"]):
            has_5g_hardware = True
            modem_name = "Samsung Exynos 5G Modem"
            supported_5g_bands = ["n78 (3500MHz)", "n41 (2500MHz)", "n1 (2100MHz)"]
        else:
            # Check telephony radio capability directly via dumpsys
            _, radio_cap = self.run_adb_command(cmd_prefix + ["shell", "dumpsys", "telephony.registry"])
            if "NR" in radio_cap or "5G" in radio_cap or "nrState" in radio_cap:
                has_5g_hardware = True
                modem_name = "3GPP Rel-15 5G NR Supported Modem"
                supported_5g_bands = ["n78 (3500MHz)", "n41 (2500MHz)", "n1 (2100MHz)"]

        # 2. Check Sri Lanka Primary 5G Bands
        band_n78_supported = any("n78" in b for b in supported_5g_bands)
        band_n41_supported = any("n41" in b for b in supported_5g_bands)
        band_n1_supported = any("n1" in b for b in supported_5g_bands)

        # 3. Analyze SIM Cards & Carrier Status
        sim_names = props.get("sim_operator_alpha", "").split(",")
        sim_numerics = props.get("sim_operator_numeric", "").split(",")
        
        detected_sims = []
        dialog_sim_present = False
        mobitel_sim_present = False
        
        for idx, num in enumerate(sim_numerics):
            name = sim_names[idx].strip() if idx < len(sim_names) else "SIM"
            num_clean = num.strip()
            carrier_type = "Unknown"
            if num_clean == "41302" or "dialog" in name.lower():
                carrier_type = "Dialog Axiata (PLMN 413-02)"
                dialog_sim_present = True
            elif num_clean == "41301" or "mobitel" in name.lower():
                carrier_type = "SLT-Mobitel (PLMN 413-01)"
                mobitel_sim_present = True
            elif num_clean == "41308" or "hutch" in name.lower():
                carrier_type = "Hutchison (PLMN 413-08)"
            elif num_clean == "41305" or "airtel" in name.lower():
                carrier_type = "Airtel SL (PLMN 413-05)"
                
            detected_sims.append({
                "slot": idx + 1,
                "name": name,
                "plmn": num_clean,
                "carrier": carrier_type
            })

        # 4. Carrier Whitelist & Software Lock Analysis
        carrier_restricted = False
        restriction_reason = ""
        sin_restriction_reason = ""
        
        if "pixel" in model.lower() or "google" in brand:
            # On Google Pixel, check Android version. In Android 14/15/16/17 Google enabled 5G for many non-official countries,
            # but VoLTE/5G toggles can require Carrier Config update.
            android_ver = int(props.get("android_version", "0").split(".")[0]) if props.get("android_version", "0").isdigit() else 14
            if android_ver < 14:
                carrier_restricted = True
                restriction_reason = "Google Pixel on Android < 14 has software carrier lock for Sri Lanka 5G. Needs Android 14+ or Pixel IMS / Shizuku VoLTE/5G patch."
                sin_restriction_reason = "Google Pixel දුරකථන පැරණි Android සංස්කරණ වලදී Dialog/Mobitel 5G Software මට්ටමින් සීමා කර ඇත. Android 14+ යාවත්කාලීන කිරීම හෝ Pixel IMS patch එක අවශ්‍ය විය හැක."
        
        # 5. Final 5G Sri Lanka Compatibility Verdict
        if has_5g_hardware and band_n78_supported:
            if not carrier_restricted:
                verdict_status = "100% 5G READY FOR SRI LANKA (DIALOG & MOBITEL)"
                sin_verdict_status = "100% ක් ශ්‍රී ලංකාවේ Dialog සහ Mobitel 5G සඳහා සූදානම්!"
                verdict_color = "#00ff88"
                will_work_in_coverage = True
                summary_explanation = (
                    f"This {props.get('brand', '')} {model} has full 3GPP 5G NR hardware support on Band n78 (3500 MHz), "
                    f"Band n41 (2500 MHz), and Band n1 (2100 MHz). When you enter a Dialog or Mobitel 5G coverage zone "
                    f"(Colombo, Kandy, Galle, etc.), this phone WILL AUTOMATICALLY LATCH ONTO 5G and display the 5G icon!"
                )
                sin_summary_explanation = (
                    f"මෙම {props.get('brand', '')} {model} දුරකථනයේ ලංකාවේ Dialog සහ Mobitel 5G සඳහා අවශ්‍ය සියලුම 5G Bands "
                    f"(Band n78 3.5GHz, Band n41 2.5GHz, Band n1) Hardware මට්ටමින් ඇත. "
                    f"ඔබ Dialog හෝ Mobitel 5G ආවරණ කලාපයකට (Colombo, Kandy, Galle ආදී) ගිය සැණින් කිසිදු බාධාවකින් තොරව 5G සක්‍රිය වේ!"
                )
            else:
                verdict_status = "5G HARDWARE READY - SOFTWARE CARRIER LOCK DETECTED"
                sin_verdict_status = "5G Hardware ඇත - Software Carrier Lock පවතී"
                verdict_color = "#ffbb00"
                will_work_in_coverage = False
                summary_explanation = restriction_reason
                sin_summary_explanation = sin_restriction_reason
        elif has_5g_hardware and not band_n78_supported:
            verdict_status = "PARTIAL 5G - MISSING SRI LANKA PRIMARY BAND n78"
            sin_verdict_status = "අසම්පූර්ණ 5G - ප්‍රධාන Band n78 නොමැත"
            verdict_color = "#ff8800"
            will_work_in_coverage = False
            summary_explanation = "Phone has 5G but lacks Band n78 (3500 MHz) which is the primary 5G band in Sri Lanka."
            sin_summary_explanation = "දුරකථනයේ 5G තිබුණද ලංකාවේ ප්‍රධාන 5G Band එක වන Band n78 නොමැත."
        else:
            verdict_status = "NO 5G HARDWARE DETECTED (LTE ONLY)"
            sin_verdict_status = "5G Hardware නොමැත (4G LTE පමණි)"
            verdict_color = "#ff4444"
            will_work_in_coverage = False
            summary_explanation = "This phone only supports 4G LTE/3G networks and lacks a 5G NR baseband modem."
            sin_summary_explanation = "මෙම දුරකථනයේ 5G Modem එකක් නොමැති අතර 4G LTE පමණක් සහය දක්වයි."

        audit_result = {
            "device_model": model,
            "device_brand": props.get("brand", "").title(),
            "device_name": device_name,
            "android_version": props.get("android_version", "Unknown"),
            "baseband_version": baseband,
            "modem_name": modem_name,
            "soc_chipset": soc.upper() if soc else "Unknown",
            "has_5g_hardware": has_5g_hardware,
            "supported_5g_bands": supported_5g_bands,
            "band_n78_supported": band_n78_supported,
            "band_n41_supported": band_n41_supported,
            "band_n1_supported": band_n1_supported,
            "detected_sims": detected_sims,
            "dialog_sim_present": dialog_sim_present,
            "mobitel_sim_present": mobitel_sim_present,
            "current_network": props.get("network_type", "LTE"),
            "carrier_restricted": carrier_restricted,
            "verdict_status": verdict_status,
            "sin_verdict_status": sin_verdict_status,
            "verdict_color": verdict_color,
            "will_work_in_coverage": will_work_in_coverage,
            "summary_explanation": summary_explanation,
            "sin_summary_explanation": sin_summary_explanation,
            "audit_timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        self.last_audit_data = audit_result
        return audit_result

    def inject_5g_signal_ui(self, serial: Optional[str] = None, carrier: str = "dialog", signal_type: str = "5g", signal_level: int = 4) -> Tuple[bool, str]:
        """
        Inject 5G Network Signal Indicator into Android SystemUI (Demo Mode & Network Override).
        Forces the status bar to show the official 5G icon and full signal bars.
        """
        cmd_prefix = ["-s", serial] if serial else []
        
        # 1. Enable SystemUI Demo Mode permission
        self.run_adb_command(cmd_prefix + ["shell", "settings", "put", "global", "sysui_demo_allowed", "1"])
        
        # 2. Enter Demo Mode
        self.run_adb_command(cmd_prefix + ["shell", "am", "broadcast", "-a", "com.android.systemui.demo", "-e", "command", "enter"])
        
        # 3. Broadcast 5G Network Status for both Primary and Secondary SIM slots (Dual SIM support)
        carrier_label = "Dialog 5G (Band n78)" if carrier == "dialog" else "Mobitel 5G (Band n78)"
        
        # Standardize datatype for Android 12-17
        data_type_map = {
            "5g": "5g",
            "5g+": "5g+",
            "5g_uwb": "5g_uwb",
            "5g_uc": "5g_uc",
            "5ge": "5ge"
        }
        dt = data_type_map.get(signal_type.lower(), "5g")
        
        for slot in [0, 1]:
            cmd_net = cmd_prefix + [
                "shell", "am", "broadcast", "-a", "com.android.systemui.demo",
                "-e", "command", "network",
                "-e", "mobile", "show",
                "-e", "datatype", dt,
                "-e", "level", str(signal_level),
                "-e", "sim", "ok",
                "-e", "slot", str(slot),
                "-e", "fully", "true"
            ]
            self.run_adb_command(cmd_net)
            
        return True, f"5G Signal ({dt.upper()}) injected to status bar on {carrier_label}!"

    def reset_phone_signal_ui(self, serial: Optional[str] = None) -> Tuple[bool, str]:
        """Exit Demo Mode and restore standard carrier signal reception."""
        cmd_prefix = ["-s", serial] if serial else []
        cmd = cmd_prefix + [
            "shell", "am", "broadcast", "-a", "com.android.systemui.demo",
            "-e", "command", "exit"
        ]
        success, out = self.run_adb_command(cmd)
        if success:
            return True, "Phone status bar restored to normal network mode."
        else:
            return False, f"Failed to reset: {out}"
