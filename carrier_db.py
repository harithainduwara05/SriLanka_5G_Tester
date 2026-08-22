"""
carrier_db.py
Sri Lanka 5G NR & 4G LTE Carrier Frequency & Spectrum Database
Specifically detailed for Dialog Axiata, SLT-Mobitel, Hutchison, and Airtel SL.
"""

from dataclasses import dataclass
from typing import List, Dict, Optional

@dataclass
class CarrierBand:
    band_number: str       # e.g. "n78", "n41", "n1", "n8", "n28"
    band_name: str         # e.g. "3.5 GHz Mid-Band TDD"
    duplex_mode: str       # "TDD" or "FDD"
    freq_dl_mhz: float     # Downlink / Center Frequency (MHz)
    bandwidth_mhz: float   # Channel Bandwidth (MHz)
    scs_khz: int           # Subcarrier Spacing (kHz) - 15 or 30
    arfcn: int             # NR-ARFCN
    gscn: int              # Global Synchronization Channel Number (SSB Raster)
    ssb_periodicity_ms: int = 20
    pci_default: int = 100

@dataclass
class TelcoCarrier:
    carrier_id: str
    name: str
    sinhala_name: str
    mcc: str               # 413 for Sri Lanka
    mnc: str               # 02 for Dialog, 01 for Mobitel, 08 for Hutch, 05 for Airtel
    plmn: str              # 41302, 41301, etc.
    primary_5g_band: str
    supported_5g_bands: List[CarrierBand]
    supported_4g_anchor_bands: List[str]
    notes: str
    sin_notes: str

# -------------------------------------------------------------
# Sri Lankan Telco 5G & 4G Frequency Definitions
# -------------------------------------------------------------

# Dialog Axiata (PLMN: 413-02)
DIALOG_BANDS = [
    CarrierBand(
        band_number="n78",
        band_name="3500 MHz (3.5 GHz C-Band TDD)",
        duplex_mode="TDD",
        freq_dl_mhz=3500.0,
        bandwidth_mhz=100.0,
        scs_khz=30,
        arfcn=633334,
        gscn=7850,
        ssb_periodicity_ms=20,
        pci_default=102
    ),
    CarrierBand(
        band_number="n1",
        band_name="2100 MHz (Mid-Band FDD - DSS)",
        duplex_mode="FDD",
        freq_dl_mhz=2140.0,
        bandwidth_mhz=20.0,
        scs_khz=15,
        arfcn=428000,
        gscn=5320,
        ssb_periodicity_ms=20,
        pci_default=101
    ),
    CarrierBand(
        band_number="n28",
        band_name="700 MHz (Low-Band FDD)",
        duplex_mode="FDD",
        freq_dl_mhz=780.0,
        bandwidth_mhz=10.0,
        scs_khz=15,
        arfcn=156000,
        gscn=1940,
        ssb_periodicity_ms=20,
        pci_default=100
    ),
]

# SLT-Mobitel (PLMN: 413-01)
MOBITEL_BANDS = [
    CarrierBand(
        band_number="n78",
        band_name="3500 MHz (3.5 GHz C-Band TDD)",
        duplex_mode="TDD",
        freq_dl_mhz=3550.0,
        bandwidth_mhz=100.0,
        scs_khz=30,
        arfcn=636666,
        gscn=7870,
        ssb_periodicity_ms=20,
        pci_default=202
    ),
    CarrierBand(
        band_number="n41",
        band_name="2500 MHz (2.5 GHz BRS/EBS TDD)",
        duplex_mode="TDD",
        freq_dl_mhz=2550.0,
        bandwidth_mhz=50.0,
        scs_khz=30,
        arfcn=510000,
        gscn=6320,
        ssb_periodicity_ms=20,
        pci_default=201
    ),
    CarrierBand(
        band_number="n8",
        band_name="900 MHz (Low-Band FDD - DSS)",
        duplex_mode="FDD",
        freq_dl_mhz=945.0,
        bandwidth_mhz=10.0,
        scs_khz=15,
        arfcn=189000,
        gscn=2350,
        ssb_periodicity_ms=20,
        pci_default=200
    ),
]

# Hutch Sri Lanka (PLMN: 413-08)
HUTCH_BANDS = [
    CarrierBand(
        band_number="n78",
        band_name="3500 MHz (3.5 GHz TDD Trial)",
        duplex_mode="TDD",
        freq_dl_mhz=3450.0,
        bandwidth_mhz=50.0,
        scs_khz=30,
        arfcn=630000,
        gscn=7800,
        ssb_periodicity_ms=20,
        pci_default=300
    )
]

# Airtel Sri Lanka / Merged (PLMN: 413-05)
AIRTEL_BANDS = [
    CarrierBand(
        band_number="n1",
        band_name="2100 MHz (Mid-Band FDD)",
        duplex_mode="FDD",
        freq_dl_mhz=2120.0,
        bandwidth_mhz=15.0,
        scs_khz=15,
        arfcn=424000,
        gscn=5290,
        ssb_periodicity_ms=20,
        pci_default=400
    )
]

SRI_LANKA_CARRIERS: Dict[str, TelcoCarrier] = {
    "dialog": TelcoCarrier(
        carrier_id="dialog",
        name="Dialog Axiata",
        sinhala_name="ඩයලොග් ආසිආටා (Dialog)",
        mcc="413",
        mnc="02",
        plmn="41302",
        primary_5g_band="n78",
        supported_5g_bands=DIALOG_BANDS,
        supported_4g_anchor_bands=["B3 (1800MHz)", "B8 (900MHz)", "B40 (2300MHz)"],
        notes="Sri Lanka's 1st 5G Trial Network. Primary 5G carrier frequency: Band n78 (3.5 GHz) with 100MHz TDD channel. 5G NSA (Non-Standalone) with LTE B3 anchor.",
        sin_notes="ශ්‍රී ලංකාවේ ප්‍රථම 5G අත්හදා බැලීම් ජාලය. ප්‍රධාන 5G සංඛ්‍යාතය Band n78 (3.5 GHz). LTE Band 3 Anchor සහිත 5G NSA තාක්ෂණයෙන් ක්‍රියාත්මක වේ."
    ),
    "mobitel": TelcoCarrier(
        carrier_id="mobitel",
        name="SLT-Mobitel",
        sinhala_name="එස්එල්ටී-මොබිටෙල් (Mobitel)",
        mcc="413",
        mnc="01",
        plmn="41301",
        primary_5g_band="n78",
        supported_5g_bands=MOBITEL_BANDS,
        supported_4g_anchor_bands=["B3 (1800MHz)", "B8 (900MHz)", "B1 (2100MHz)"],
        notes="National Mobile Service Provider. Operates 5G on Band n78 (3.5 GHz) and Band n41 (2.5 GHz). 5G NSA with LTE B3/B1 anchor.",
        sin_notes="ජාතික ජංගම දුරකථන ජාලය. Band n78 (3.5 GHz) සහ Band n41 (2.5 GHz) හරහා 5G සේවා ලබාදේ. LTE B3/B1 Anchor සහිත 5G NSA තාක්ෂණය."
    ),
    "hutch": TelcoCarrier(
        carrier_id="hutch",
        name="Hutchison Telecommunications",
        sinhala_name="හච් (Hutch)",
        mcc="413",
        mnc="08",
        plmn="41308",
        primary_5g_band="n78",
        supported_5g_bands=HUTCH_BANDS,
        supported_4g_anchor_bands=["B3 (1800MHz)", "B8 (900MHz)"],
        notes="Hutch 5G Trial Network operating on Band n78 3.5GHz spectrum.",
        sin_notes="හච් 5G අත්හදා බැලීම් ජාලය Band n78 3.5GHz කලාපයේ ක්‍රියාත්මක වේ."
    ),
    "airtel": TelcoCarrier(
        carrier_id="airtel",
        name="Airtel Sri Lanka",
        sinhala_name="එයාර්ටෙල් (Airtel)",
        mcc="413",
        mnc="05",
        plmn="41305",
        primary_5g_band="n1",
        supported_5g_bands=AIRTEL_BANDS,
        supported_4g_anchor_bands=["B3 (1800MHz)", "B40 (2300MHz)"],
        notes="Airtel SL 5G Ready spectrum on 2100MHz (Band n1) & 1800MHz.",
        sin_notes="එයාර්ටෙල් 5G Spectrum Band n1 (2100MHz) හරහා."
    )
}

# -------------------------------------------------------------
# 3GPP Frequency Calculation Helpers
# -------------------------------------------------------------

def freq_to_nrarfcn(freq_mhz: float) -> int:
    """
    Calculate 3GPP NR-ARFCN from Frequency in MHz.
    3GPP TS 38.104 Section 5.4.2.1
    """
    if freq_mhz < 3000.0:
        # Range 0 - 3000 MHz (Delta F = 5 kHz)
        f_ref_offs = 0.0
        n_ref_offs = 0
        delta_f = 0.005 # 5 kHz = 0.005 MHz
    elif freq_mhz <= 24250.0:
        # Range 3000 - 24250 MHz (Delta F = 15 kHz)
        f_ref_offs = 3000.0
        n_ref_offs = 600000
        delta_f = 0.015 # 15 kHz = 0.015 MHz
    else:
        # Range 24250 - 100000 MHz (Delta F = 60 kHz)
        f_ref_offs = 24250.08
        n_ref_offs = 2016667
        delta_f = 0.060
    
    n_ref = n_ref_offs + round((freq_mhz - f_ref_offs) / delta_f)
    return int(n_ref)

def nrarfcn_to_freq(nrarfcn: int) -> float:
    """
    Calculate Frequency in MHz from 3GPP NR-ARFCN.
    """
    if nrarfcn < 600000:
        return 0.0 + 0.005 * nrarfcn
    elif nrarfcn <= 2016666:
        return 3000.0 + 0.015 * (nrarfcn - 600000)
    else:
        return 24250.08 + 0.060 * (nrarfcn - 2016667)

def freq_to_gscn(freq_mhz: float) -> int:
    """
    Calculate Global Synchronization Channel Number (GSCN) for SSB.
    3GPP TS 38.104 Section 5.4.3.1
    """
    if freq_mhz < 3000.0:
        # Range 0 - 3000 MHz: N = 1..2499, M in {1,3,5}
        # F_SSB = N * 1200 kHz + M * 50 kHz
        n = int(freq_mhz / 1.2)
        m = 3
        gscn = 3 * n + (m - 3) // 2
        return max(1, gscn)
    elif freq_mhz <= 24250.0:
        # Range 3000 - 24250 MHz: F_SSB = 3000 MHz + N * 1.44 MHz
        n = round((freq_mhz - 3000.0) / 1.44)
        gscn = 7499 + n
        return int(gscn)
    else:
        # mmWave
        n = round((freq_mhz - 24250.08) / 17.28)
        return int(22256 + n)

def get_carrier(carrier_id: str) -> Optional[TelcoCarrier]:
    return SRI_LANKA_CARRIERS.get(carrier_id.lower())
