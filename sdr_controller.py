"""
sdr_controller.py
Software Defined Radio (SDR) Controller & 5G Base Station (gNodeB / Open5GS) Configuration Suite.
Supports HackRF One, BladeRF, USRP, and LimeSDR for Sri Lankan 5G NR carriers (Dialog & Mobitel).
"""

import os
from typing import Dict, Any

class SDRController:
    def __init__(self):
        pass

    @staticmethod
    def get_hackrf_tx_command(
        iq_file: str,
        freq_hz: int = 3500000000,
        sample_rate_hz: int = 30720000,
        tx_vga_gain: int = 35,
        amp_enable: bool = True,
        repeat: bool = True
    ) -> str:
        """Generate HackRF One transmit command."""
        amp_flag = "-a 1" if amp_enable else "-a 0"
        repeat_flag = "-R" if repeat else ""
        return f'hackrf_transfer -t "{iq_file}" -f {freq_hz} -s {sample_rate_hz} {amp_flag} -x {tx_vga_gain} {repeat_flag}'

    @staticmethod
    def get_bladerf_tx_command(
        iq_file: str,
        freq_hz: int = 3500000000,
        sample_rate_hz: int = 30720000,
        tx_gain_db: int = 20
    ) -> str:
        """Generate BladeRF transmit script."""
        return (
            f"bladeRF-cli -e \"set frequency tx {freq_hz}; "
            f"set samplerate tx {sample_rate_hz}; "
            f"set bandwidth tx {sample_rate_hz}; "
            f"set txvga1 {tx_gain_db}; "
            f"tx config file={iq_file} format=bin; "
            f"tx start; tx wait\""
        )

    @staticmethod
    def get_usrp_tx_command(
        iq_file: str,
        freq_hz: int = 3500000000,
        sample_rate_hz: int = 30720000,
        gain_db: int = 70
    ) -> str:
        """Generate USRP UHD replay/transmit command."""
        return f'tx_samples_from_file --file "{iq_file}" --type float --freq {freq_hz} --rate {sample_rate_hz} --gain {gain_db} --repeat'

    @staticmethod
    def generate_srsran_gnb_config(
        carrier_name: str,
        mcc: str = "413",
        mnc: str = "02",
        band_num: int = 78,
        freq_dl_mhz: float = 3500.0,
        bandwidth_mhz: int = 20,
        pci: int = 102
    ) -> str:
        """
        Generate srsRAN 5G Project (srsgnb) YAML configuration for Sri Lankan Telco.
        """
        # Map bandwidth to PRBs (for SCS 30kHz)
        prb_map = {10: 24, 20: 51, 40: 106, 50: 133, 100: 273}
        prbs = prb_map.get(bandwidth_mhz, 51)
        
        config = f"""# =========================================================
# srsRAN 5G gNodeB Configuration for {carrier_name}
# Sri Lanka 5G Test Network (PLMN: {mcc}-{mnc})
# =========================================================

cu_cp:
  amf:
    addr: 127.0.0.5
    port: 38412
    bind_addr: 127.0.0.1
    supported_tracking_areas:
      - tac: 1
        plmn_list:
          - plmn: "{mcc}{mnc}"
            tai_slice_support_list:
              - sst: 1

ru_sdr:
  device_driver: uhd # or bladeRF / soapy for HackRF
  device_args: type=b200 # or "driver=hackrf"
  srate: {30.72 if bandwidth_mhz == 20 else 61.44}
  tx_gain: 70
  rx_gain: 50

cell_cfg:
  dl_arfcn: {633334 if band_num == 78 else 428000}
  band: {band_num}
  channel_bandwidth_MHz: {bandwidth_mhz}
  common_scs: 30
  plmn: "{mcc}{mnc}"
  tac: 1
  pci: {pci}
  pdsch:
    mc_table: qam64
  pusch:
    min_k2: 2

log:
  filename: /tmp/srsgnb_{carrier_name.lower()}.log
  all_level: info
"""
        return config

    @staticmethod
    def generate_open5gs_core_config(mcc: str = "413", mnc: str = "02") -> str:
        """
        Generate Open5GS Core Network (AMF/SMF/UPF) basic PLMN profile.
        """
        return f"""# =========================================================
# Open5GS 5G Core Network (AMF Config) for Sri Lanka
# PLMN: {mcc}-{mnc}
# =========================================================

amf:
  sbi:
    addr: 127.0.0.5
    port: 7777
  ngap:
    addr: 127.0.0.5
  guami:
    - plmn_id:
        mcc: {mcc}
        mnc: {mnc}
      amf_id:
        region: 2
        set: 1
  tai:
    - plmn_id:
        mcc: {mcc}
        mnc: {mnc}
      tac: 1
  plmn_support:
    - plmn_id:
        mcc: {mcc}
        mnc: {mnc}
      s_nssai:
        - sst: 1
          sd: 000001
  security:
    integrity_order: [ NIA2, NIA1, NIA0 ]
    ciphering_order: [ NEA0, NEA1, NEA2 ]
  network_name:
    full: "Dialog 5G Test Network"
    short: "Dialog 5G"
"""
