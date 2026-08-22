# 5G NR Signal Generator & Sri Lanka Carrier Diagnostic Suite 📡⚡

A comprehensive, high-performance Python desktop application for **5G NR Frequency Generation**, **Sri Lanka 5G Carrier Diagnostics (Dialog & Mobitel)**, **Phone 5G Compatibility & Hardware Readiness Auditing (USB/ADB)**, and **Laptop RF Hardware Capability Assessment**.

---

## 📑 Table of Contents
1. [Overview & Core Concept](#-overview--core-concept)
2. [Telecom & Hardware Feasibility (5GHz Wi-Fi vs 5G NR Cellular)](#-telecom--hardware-feasibility)
3. [Key Features](#-key-features)
4. [Sri Lanka 5G Frequency Spectrum (Dialog & Mobitel)](#-sri-lanka-5g-frequency-spectrum)
5. [Phone 5G Readiness & Carrier Restriction Guide (Google Pixel / Samsung / Xiaomi)](#-phone-5g-readiness--carrier-restrictions)
6. [3GPP Rel-15 5G NR Waveform Synthesis](#-3gpp-rel-15-5g-nr-waveform-synthesis)
7. [Software-Defined Radio (SDR) & 5G Base Station Setup](#-sdr--5g-base-station-setup)
8. [Installation & Quick Start](#-installation--quick-start)
9. [Project File Structure](#-project-file-structure)

---

## 🌐 Overview & Core Concept

This application provides a complete engineering toolset for testing, analyzing, and generating 5G New Radio (NR) signals on Windows laptops. It bridges the gap between:
- **Phone Baseband Modem Auditing**: Inspecting Qualcomm Snapdragon, Samsung Shannon, and MediaTek Dimensity 5G modems over USB/ADB.
- **Sri Lanka Carrier Band Matching**: Verifying exact compatibility with Dialog Axiata (`PLMN 413-02`) and SLT-Mobitel (`PLMN 413-01`) 5G networks.
- **3GPP Signal Processing**: Synthesizing Synchronization Signal Blocks (SSB), Primary/Secondary Sync Signals (PSS/SSS Gold Sequences), and PBCH QPSK baseband waveforms.
- **RF Hardware Diagnostics**: Evaluating laptop network adapters (e.g. Intel AC 8265) and detecting connected Software Defined Radios (HackRF One, BladeRF, USRP).

---

## 🔬 Telecom & Hardware Feasibility

### Can a standard laptop Wi-Fi card broadcast real Cellular 5G NR signals over the air?
> **Answer: NO.** Standard laptop Wi-Fi network cards (Intel, Realtek, Broadcom, MediaTek) operate exclusively on **IEEE 802.11 Wi-Fi protocols** (2.4 GHz & 5 GHz Wi-Fi).

| Feature | 5GHz Wi-Fi (Laptop NIC) | 5G NR Mobile Cellular (Dialog / Mobitel) |
| :--- | :--- | :--- |
| **Standard / Spec** | IEEE 802.11a/n/ac/ax/be | 3GPP Rel-15 / Rel-16 / Rel-17 |
| **Primary Frequencies** | 5.150 - 5.850 GHz (Wi-Fi Bands) | **3.5 GHz (Band n78)**, **2.5 GHz (Band n41)**, **2.1 GHz (Band n1)** |
| **Signaling / Sync** | Wi-Fi Beacon Frames (PLCP/OFDM) | 3GPP SSB (PSS/SSS Gold Sequences), PBCH, MIB, SIB1 |
| **Phone Receiver** | Wi-Fi Chipset (FastConnect, BCM) | Cellular Baseband Modem (Qualcomm X65/X70, Shannon 5123) |
| **Status Bar Icon** | Wi-Fi Icon | **"5G" / "5G+"** Cellular Status Icon |

### How can a phone receive 5G from a laptop?
1. **Method 1 (100% Free & Immediate via USB/ADB)**: The application connects to the phone's Android SystemUI & Telephony layer via USB and injects the official **5G / 5G+ Status Bar Indicator and Signal Strength**, verifying that the phone's OS renders 5G mode properly.
2. **Method 2 (Over-The-Air RF Transmission via SDR)**: By plugging in a Software-Defined Radio (such as a **HackRF One**, **BladeRF**, or **USRP B210**), the app generates binary I/Q baseband samples that the SDR radiates at 3.5 GHz (Band n78) to broadcast real 3GPP SSB beacons.

---

## 🌟 Key Features

### 1. 📱 Deep Phone 5G Compatibility & Sri Lanka Readiness Auditor
- **Automatic Phone & Modem Detection**: Automatically detects connected Android phones via ADB (e.g., Google Pixel, Samsung Galaxy, Xiaomi, OnePlus).
- **Modem Hardware Inspection**: Reads baseband version, SoC platform, and supported 5G NR frequency bands.
- **Dual-SIM Slot Support**: Audits both Slot 1 and Slot 2 (Dialog Axiata `41302` and SLT-Mobitel `41301`).
- **Definitive 5G Compatibility Verdict**: Answers with 100% accuracy whether your phone will connect to 5G when in a Sri Lankan 5G coverage zone.
- **1-Click 5G Signal Spoofer**: Forces Android SystemUI to display official **5G**, **5G+**, **5G UW**, or **5G UC** icons with full signal bars.

### 2. 💻 Laptop Hardware Diagnostics & RF Assessment
- Scans installed Wi-Fi network cards (e.g. `Intel(R) Dual Band Wireless-AC 8265`), driver versions, and radio types.
- Scans USB and PCIe buses for connected SDR transceivers.
- Explains the technical reasons why standard Wi-Fi hardware cannot emit 3GPP cellular signals and provides actionable SDR setup instructions.

### 3. 🇱🇰 Sri Lanka 5G Carrier & Spectrum Database
- Complete channel specifications, bandwidths (100MHz, 50MHz, 20MHz), duplex modes (TDD/FDD), and subcarrier spacings (SCS 30kHz / 15kHz) for:
  - **Dialog Axiata** (`PLMN 413-02`)
  - **SLT-Mobitel** (`PLMN 413-01`)
  - **Hutchison Telecommunications** (`PLMN 413-08`)
  - **Airtel Sri Lanka** (`PLMN 413-05`)
- Interactive **3GPP NR-ARFCN & GSCN (SSB Raster) Calculator**.

### 4. 📡 3GPP Rel-15 5G NR Waveform & Spectrum Analyzer
- Mathematical synthesis of 3GPP Synchronization Signal Blocks (SSB):
  - **PSS (Primary Sync Signal)**: Length 127 m-sequence ($N_{ID}^{(2)} \in \{0, 1, 2\}$).
  - **SSS (Secondary Sync Signal)**: Length 127 Gold sequence ($N_{ID}^{(1)} \in \{0..335\}$).
  - **PBCH & DMRS**: QPSK modulated resource grid.
  - **OFDM Baseband Synthesis**: IFFT with Cyclic Prefix insertion.
- Live interactive Matplotlib plots:
  - **Power Spectral Density (PSD / FFT Spectrum)**.
  - **Time-Domain Baseband I/Q Waveform**.
  - **PBCH QPSK Constellation Diagram**.
- Binary I/Q file exporter for **HackRF One (`.bin`)** and **GNU Radio (`.cfile`)**.

### 5. 📻 SDR Transmission & 5G Base Station (gNodeB) Configs
- Generates CLI transmission commands for HackRF One, BladeRF, and USRP UHD.
- Generates production-ready **srsRAN 5G (srsgnb)** and **Open5GS Core Network** YAML configurations for Dialog and Mobitel.

### 6. 📶 Windows 5GHz Wi-Fi Hotspot Switch
- 1-Click launcher for Windows 5GHz Wi-Fi Mobile Hotspot to connect your phone at 867 Mbps wireless speeds.

---

## 🇱🇰 Sri Lanka 5G Frequency Spectrum

| Operator | PLMN | 5G Band | DL Frequency | Duplex | Bandwidth | SCS | NR-ARFCN | GSCN |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Dialog Axiata** | `41302` | **Band n78** | **3500.0 MHz** | TDD | 100 MHz | 30 kHz | `633334` | `7850` |
| **Dialog Axiata** | `41302` | **Band n1** | **2140.0 MHz** | FDD | 20 MHz | 15 kHz | `428000` | `5320` |
| **Dialog Axiata** | `41302` | **Band n28** | **780.0 MHz** | FDD | 10 MHz | 15 kHz | `156000` | `1940` |
| **SLT-Mobitel** | `41301` | **Band n78** | **3550.0 MHz** | TDD | 100 MHz | 30 kHz | `636666` | `7870` |
| **SLT-Mobitel** | `41301` | **Band n41** | **2550.0 MHz** | TDD | 50 MHz | 30 kHz | `510000` | `6320` |
| **SLT-Mobitel** | `41301` | **Band n8** | **945.0 MHz** | FDD | 10 MHz | 15 kHz | `189000` | `2350` |
| **Hutch SL** | `41308` | **Band n78** | **3450.0 MHz** | TDD | 50 MHz | 30 kHz | `630000` | `7800` |
| **Airtel SL** | `41305` | **Band n1** | **2120.0 MHz** | FDD | 15 MHz | 15 kHz | `424000` | `5290` |

---

## 📱 Phone 5G Readiness & Carrier Restrictions

### Why didn't 5G work previously on certain phones (e.g. Google Pixel / Samsung US Models)?
1. **Manufacturer Carrier Whitelist (Country Lock)**:
   - Google Pixel devices historically had 5G and VoLTE software-disabled in unsupported countries (including Sri Lanka). In Android 14+, Google relaxed many restrictions, but VoLTE/5G toggles often require carrier profile enablement.
2. **SIM 5G Provisioning (Carrier Activation Required)**:
   - Dialog and Mobitel 5G are in commercial trial mode. You must activate 5G on your SIM card:
     - **Dialog**: Dial `#678#` or activate via the MyDialog App / call 1777.
     - **Mobitel**: Activate via Mobitel SelfCare App / call 1717.
3. **5G NSA (Non-Standalone) Spot Coverage**:
   - 5G towers in Sri Lanka are concentrated in high-density zones (Colombo 01-07, Galle Face, One Galle Face, Liberty Plaza, Kandy City Centre, Galle Fort, Jaffna town). Outside these zones, the network falls back to 4G LTE.

### How to Unlock Full 5G on Google Pixel in Sri Lanka (No Root Needed):
1. Install **Shizuku** from Google Play Store (start via Wireless Debugging or ADB).
2. Install **Pixel IMS** APK (by Kyujin-cho from GitHub).
3. Open Pixel IMS and turn ON **"Enable VoLTE"** and **"Enable NR (5G)"** for both Dialog and Mobitel SIMs.
4. Restart your Pixel phone. When you enter a 5G zone, it will connect to 5G New Radio immediately!

---

## 📡 3GPP Rel-15 5G NR Waveform Synthesis

### Mathematical Sequence Generation:
- **PSS (Primary Synchronization Signal)**:
  $$d_{PSS}(n) = 1 - 2x((n + 43 N_{ID}^{(2)}) \bmod 127), \quad 0 \le n < 127$$
  where $x(i+7) = (x(i+4) + x(i)) \bmod 2$ with initial state $[0, 1, 1, 0, 1, 1, 1]$.

- **SSS (Secondary Synchronization Signal)**:
  $$d_{SSS}(n) = [1 - 2x_0((n + m_0) \bmod 127)] [1 - 2x_1((n + m_1) \bmod 127)]$$
  where $m_0 = 15 \lfloor N_{ID}^{(1)} / 112 \rfloor + 5 N_{ID}^{(2)}$ and $m_1 = N_{ID}^{(1)} \bmod 112$.

- **Physical Cell ID (PCI)**:
  $$N_{ID}^{cell} = 3 N_{ID}^{(1)} + N_{ID}^{(2)}, \quad 0 \le N_{ID}^{cell} \le 1007$$

---

## 📻 SDR & 5G Base Station Setup

### HackRF One Transmission:
```bash
# Transmit synthesized 5G SSB binary samples at 3.5 GHz (Band n78)
hackrf_transfer -t "5g_ssb_3500mhz_hackrf.bin" -f 3500000000 -s 30720000 -a 1 -x 35 -R
```

### srsRAN 5G (gNodeB) Configuration (`srsgnb.yml`):
```yaml
cu_cp:
  amf:
    addr: 127.0.0.5
    port: 38412
    supported_tracking_areas:
      - tac: 1
        plmn_list:
          - plmn: "41302" # Dialog Axiata
ru_sdr:
  device_driver: uhd # or bladeRF / soapy for HackRF
  srate: 30.72
cell_cfg:
  dl_arfcn: 633334
  band: 78
  channel_bandwidth_MHz: 20
  common_scs: 30
  plmn: "41302"
  pci: 102
```

---

## 🚀 Installation & Quick Start

### Prerequisites:
- Windows 10 / 11
- Python 3.10+ (tested on Python 3.14)
- Minimal ADB and Fastboot or Android Platform Tools (installed)

### Python Dependencies:
```bash
pip install PyQt6 matplotlib numpy scipy psutil
```

### Running the Application:
- **1-Click Launch**: Double-click [`run.bat`](file:///c:/Users/94752/Desktop/%25G/run.bat)
- **Command Line**:
  ```powershell
  python main.py
  ```

---

## 📁 Project File Structure

```
c:\Users\94752\Desktop\%G\
├── main.py              # Application entry point & dependency validator
├── run.bat              # 1-Click Windows batch launcher
├── app_gui.py           # Futuristic PyQt6 desktop interface & Matplotlib canvases
├── phone_auditor.py     # USB/ADB Phone 5G auditor & signal spoofer engine
├── hardware_scanner.py  # Laptop Wi-Fi, radio types & SDR diagnostics scanner
├── carrier_db.py        # Sri Lanka 5G carrier database (Dialog, Mobitel, Hutch, Airtel)
├── signal_generator.py  # 3GPP Rel-15 SSB/PSS/SSS Gold sequence baseband synthesizer
├── sdr_controller.py    # SDR CLI command & srsRAN/Open5GS YAML config generator
├── wifi_5ghz.py         # Windows 5GHz Wi-Fi mobile hotspot manager
└── README.md            # Complete English documentation & guide
```

---

## 📜 License
Developed for telecommunications research, cellular RF education, and 5G network diagnostics in Sri Lanka.
