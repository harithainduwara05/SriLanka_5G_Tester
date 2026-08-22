"""
app_gui.py
Futuristic Desktop GUI for 5G NR Signal Generator, Sri Lanka Carrier Database,
Phone 5G Compatibility & Signal Spoofer, and Laptop Hardware Diagnostics.
Built with PyQt6 and Matplotlib.
"""

import sys
import os
import time
import numpy as np

from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QComboBox, QSpinBox, QDoubleSpinBox,
    QTabWidget, QGroupBox, QTextEdit, QTableWidget, QTableWidgetItem,
    QHeaderView, QProgressBar, QMessageBox, QFileDialog, QScrollArea,
    QFrame, QSplitter, QCheckBox
)
from PyQt6.QtCore import Qt, QTimer, QThread, pyqtSignal
from PyQt6.QtGui import QFont, QColor, QPalette, QIcon, QPixmap

import matplotlib
matplotlib.use("QtAgg")
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

# Import backend modules
from carrier_db import (
    SRI_LANKA_CARRIERS, DIALOG_BANDS, MOBITEL_BANDS,
    freq_to_nrarfcn, nrarfcn_to_freq, freq_to_gscn, get_carrier
)
from hardware_scanner import HardwareScanner
from phone_auditor import PhoneAuditor
from signal_generator import SignalGenerator5G
from sdr_controller import SDRController
from wifi_5ghz import WiFi5GHzManager

# -------------------------------------------------------------
# Modern Dark Cyber Styling QSS
# -------------------------------------------------------------
CYBER_QSS = """
QMainWindow, QWidget {
    background-color: #0b0f19;
    color: #e6edf3;
    font-family: 'Segoe UI', 'Helvetica Neue', Arial, sans-serif;
    font-size: 13px;
}

QTabWidget::pane {
    border: 1px solid #1f293d;
    background: #0f1422;
    border-radius: 8px;
    padding: 6px;
}

QTabBar::tab {
    background: #141b2d;
    color: #8b9bb4;
    border: 1px solid #1f293d;
    padding: 10px 18px;
    margin-right: 4px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    font-weight: bold;
}

QTabBar::tab:selected {
    background: #00f0ff;
    color: #0b0f19;
    border: 1px solid #00f0ff;
}

QTabBar::tab:hover:!selected {
    background: #1e2942;
    color: #ffffff;
}

QGroupBox {
    border: 1px solid #222f49;
    border-radius: 8px;
    margin-top: 18px;
    padding-top: 14px;
    font-weight: bold;
    color: #00f0ff;
}

QGroupBox::title {
    subcontrol-origin: margin;
    subcontrol-position: top left;
    padding: 0 8px;
    background-color: #0b0f19;
}

QPushButton {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0052cc, stop:1 #0080ff);
    color: #ffffff;
    border: none;
    border-radius: 6px;
    padding: 8px 16px;
    font-weight: bold;
}

QPushButton:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #0066ff, stop:1 #00aaff);
}

QPushButton:pressed {
    background: #0044aa;
}

QPushButton#btn_green {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00875a, stop:1 #00c774);
    color: #0b0f19;
}
QPushButton#btn_green:hover {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #00b377, stop:1 #00ff88);
}

QPushButton#btn_red {
    background: qlineargradient(x1:0, y1:0, x2:1, y2:0, stop:0 #990033, stop:1 #e6004c);
}
QPushButton#btn_red:hover {
    background: #ff1a66;
}

QComboBox, QSpinBox, QDoubleSpinBox, QTextEdit {
    background-color: #141a29;
    border: 1px solid #273552;
    border-radius: 5px;
    color: #f0f6fc;
    padding: 5px;
    selection-background-color: #0080ff;
}

QComboBox:hover, QSpinBox:hover, QTextEdit:hover {
    border: 1px solid #00f0ff;
}

QTableWidget {
    background-color: #111726;
    gridline-color: #212c45;
    border: 1px solid #212c45;
    border-radius: 6px;
    color: #e6edf3;
}

QTableWidget::item:selected {
    background-color: #0052cc;
    color: #ffffff;
}

QHeaderView::section {
    background-color: #162035;
    color: #00f0ff;
    padding: 6px;
    font-weight: bold;
    border: 1px solid #212c45;
}

QScrollBar:vertical {
    background: #0f1422;
    width: 10px;
    border-radius: 5px;
}
QScrollBar::handle:vertical {
    background: #273552;
    border-radius: 5px;
}
QScrollBar::handle:vertical:hover {
    background: #00f0ff;
}
"""

# -------------------------------------------------------------
# Background Worker Threads
# -------------------------------------------------------------

class PhoneAuditWorker(QThread):
    finished = pyqtSignal(dict)

    def __init__(self, auditor: PhoneAuditor):
        super().__init__()
        self.auditor = auditor

    def run(self):
        res = self.auditor.perform_sri_lanka_5g_audit()
        self.finished.emit(res)

class HardwareScanWorker(QThread):
    finished = pyqtSignal(dict)

    def __init__(self, scanner: HardwareScanner):
        super().__init__()
        self.scanner = scanner

    def run(self):
        res = self.scanner.scan_all_hardware()
        self.finished.emit(res)

# -------------------------------------------------------------
# Main Application Window
# -------------------------------------------------------------

class FiveGStudioApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("5G NR Signal Generator & Sri Lanka Carrier Diagnostic Suite (Dialog & Mobitel)")
        self.resize(1200, 840)
        self.setStyleSheet(CYBER_QSS)

        # Backend engines
        self.auditor = PhoneAuditor()
        self.scanner = HardwareScanner()
        self.generator = SignalGenerator5G()
        self.wifi_mgr = WiFi5GHzManager()

        # Language state: English
        self.lang = "EN"

        # Cache data
        self.cached_audit = {}
        self.cached_hardware = {}
        self.current_iq_data = None
        self.current_freq_mhz = 3500.0

        self._init_ui()

        # Auto-run initial scans
        QTimer.singleShot(400, self.on_refresh_phone_audit)
        QTimer.singleShot(800, self.on_refresh_hardware_scan)

    def _init_ui(self):
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(14, 14, 14, 14)
        main_layout.setSpacing(10)

        # Status Bar (initialize early)
        self.lbl_status = QLabel("System Ready. All 5G NR Engine modules loaded.")
        self.lbl_status.setStyleSheet("color: #8b9bb4; font-size: 11px; padding: 4px;")

        # Top Header Bar
        header_widget = self._create_header()
        main_layout.addWidget(header_widget)

        # Main Tabs
        self.tabs = QTabWidget()
        main_layout.addWidget(self.tabs)

        # Tab 1: Phone 5G Compatibility & Signal Spoofer
        self.tab_phone = self._create_phone_tab()
        self.tabs.addTab(self.tab_phone, "📱 Phone 5G Compatibility & Spoofer")

        # Tab 2: Laptop Hardware Diagnostics & RF Verdict
        self.tab_hw = self._create_hardware_tab()
        self.tabs.addTab(self.tab_hw, "💻 Laptop Hardware & RF Diagnostics")

        # Tab 3: Sri Lanka 5G Carrier & Spectrum DB
        self.tab_carrier = self._create_carrier_tab()
        self.tabs.addTab(self.tab_carrier, "🇱🇰 Sri Lanka 5G Carriers (Dialog & Mobitel)")

        # Tab 4: 3GPP 5G Waveform & Spectrum Analyzer
        self.tab_wave = self._create_waveform_tab()
        self.tabs.addTab(self.tab_wave, "📡 3GPP 5G Waveform & Spectrum Analyzer")

        # Tab 5: SDR Broadcast & 5G Core Configs
        self.tab_sdr = self._create_sdr_tab()
        self.tabs.addTab(self.tab_sdr, "📻 SDR Transmission & 5G Base Station")

        # Tab 6: 5GHz Wi-Fi Hotspot Switch
        self.tab_wifi = self._create_wifi_tab()
        self.tabs.addTab(self.tab_wifi, "📶 5GHz Wi-Fi Hotspot Switch")

        # Add status bar to bottom of layout
        main_layout.addWidget(self.lbl_status)

    def _create_header(self) -> QWidget:
        header = QFrame()
        header.setStyleSheet("background: #101726; border: 1px solid #1f2d48; border-radius: 8px; padding: 6px;")
        layout = QHBoxLayout(header)
        layout.setContentsMargins(12, 8, 12, 8)

        # Title & Subtitle
        title_box = QVBoxLayout()
        self.lbl_main_title = QLabel("⚡ 5G NR SIGNAL GENERATOR & HARDWARE DIAGNOSTIC SUITE")
        self.lbl_main_title.setStyleSheet("font-size: 18px; font-weight: bold; color: #00f0ff; letter-spacing: 1px;")
        self.lbl_sub_title = QLabel("Sri Lanka 5G NR Carrier Frequency Engine | Dialog (413-02) & Mobitel (413-01) Compatibility Auditor")
        self.lbl_sub_title.setStyleSheet("font-size: 12px; color: #8fa0be;")
        title_box.addWidget(self.lbl_main_title)
        title_box.addWidget(self.lbl_sub_title)
        layout.addLayout(title_box)

        layout.addStretch()

        # Engine Status Badge
        self.lbl_badge = QLabel("🟢 5G ENGINE: ACTIVE (ENGLISH)")
        self.lbl_badge.setStyleSheet("color: #00ff88; font-weight: bold; padding: 6px 12px; background: #0f1c2e; border: 1px solid #00ff88; border-radius: 6px; font-size: 11px;")
        layout.addWidget(self.lbl_badge)

        return header

    def toggle_language(self):
        self.lang = "EN" if self.lang == "SIN" else "SIN"
        self._update_language_texts()

    def _update_language_texts(self):
        if self.lang == "SIN":
            self.lbl_sub_title.setText("ශ්‍රී ලංකා 5G NR Spectrum Engine | Dialog (413-02) සහ Mobitel (413-01) Phone 5G Compatibility පරීක්ෂක")
            self.tabs.setTabText(0, "📱 Phone 5G පරීක්ෂාව සහ Spoofer")
            self.tabs.setTabText(1, "💻 Laptop Hardware & RF තත්ත්වය")
            self.tabs.setTabText(2, "🇱🇰 ලංකාවේ 5G ජාල (Dialog/Mobitel)")
            self.tabs.setTabText(3, "📡 3GPP 5G Waveform & Spectrum")
            self.tabs.setTabText(4, "📻 SDR & 5G Base Station Configs")
            self.tabs.setTabText(5, "📶 5GHz Wi-Fi Hotspot Switch")
        else:
            self.lbl_sub_title.setText("Sri Lanka 5G NR Carrier Frequency Engine | Dialog (413-02) & Mobitel (413-01) Compatibility Auditor")
            self.tabs.setTabText(0, "📱 Phone 5G Compatibility & Spoofer")
            self.tabs.setTabText(1, "💻 Laptop Hardware & RF Diagnostics")
            self.tabs.setTabText(2, "🇱🇰 Sri Lanka 5G Carriers (Dialog & Mobitel)")
            self.tabs.setTabText(3, "📡 3GPP 5G Waveform & Spectrum Analyzer")
            self.tabs.setTabText(4, "📻 SDR Transmission & 5G Base Station")
            self.tabs.setTabText(5, "📶 5GHz Wi-Fi Hotspot Switch")

        # Refresh tab contents
        if self.cached_audit:
            self._render_phone_audit(self.cached_audit)
        if self.cached_hardware:
            self._render_hardware_scan(self.cached_hardware)

    # -------------------------------------------------------------
    # TAB 1: PHONE 5G AUDITOR & SIGNAL SPOOFER
    # -------------------------------------------------------------
    def _create_phone_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(12)

        # Top Control Bar
        ctrl_bar = QHBoxLayout()
        self.lbl_phone_status_header = QLabel("🔗 Connected Phone Status: Detecting...")
        self.lbl_phone_status_header.setStyleSheet("font-size: 14px; font-weight: bold; color: #00ff88;")
        ctrl_bar.addWidget(self.lbl_phone_status_header)
        ctrl_bar.addStretch()

        btn_audit = QPushButton("🔍 Re-Audit Phone 5G Hardware")
        btn_audit.clicked.connect(self.on_refresh_phone_audit)
        ctrl_bar.addWidget(btn_audit)
        layout.addLayout(ctrl_bar)

        # 5G Readiness Verdict Banner (Highlight Box)
        self.box_verdict = QFrame()
        self.box_verdict.setStyleSheet("background: #131b2e; border: 2px solid #00ff88; border-radius: 8px; padding: 12px;")
        verdict_layout = QVBoxLayout(self.box_verdict)
        self.lbl_verdict_title = QLabel("AUDITING PHONE 5G COMPATIBILITY...")
        self.lbl_verdict_title.setStyleSheet("font-size: 16px; font-weight: bold; color: #00ff88;")
        self.lbl_verdict_desc = QLabel("Connecting to USB/ADB interface to query Qualcomm/Shannon/Dimensity 5G modem...")
        self.lbl_verdict_desc.setWordWrap(True)
        self.lbl_verdict_desc.setStyleSheet("font-size: 13px; color: #d0d7de; line-height: 1.4;")
        verdict_layout.addWidget(self.lbl_verdict_title)
        verdict_layout.addWidget(self.lbl_verdict_desc)
        layout.addWidget(self.box_verdict)

        # Middle Section: 2 Columns (Phone Specs & Sri Lanka Carrier Analysis)
        mid_layout = QHBoxLayout()

        # Left Column: Device & Modem Specs
        grp_specs = QGroupBox("📱 Device Hardware & Modem Specifications")
        specs_layout = QVBoxLayout(grp_specs)
        self.txt_phone_specs = QTextEdit()
        self.txt_phone_specs.setReadOnly(True)
        self.txt_phone_specs.setStyleSheet("background: #0f1422; border: 1px solid #1f2a40; font-family: Consolas, monospace; font-size: 12px;")
        specs_layout.addWidget(self.txt_phone_specs)
        mid_layout.addWidget(grp_specs, 1)

        # Right Column: Sri Lanka 5G Band Match
        grp_bands = QGroupBox("🇱🇰 Sri Lanka 5G Band Compatibility Match")
        bands_layout = QVBoxLayout(grp_bands)
        self.tbl_phone_bands = QTableWidget(4, 4)
        self.tbl_phone_bands.setHorizontalHeaderLabels(["5G Band", "Carrier", "Frequency", "Modem Support"])
        self.tbl_phone_bands.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        bands_layout.addWidget(self.tbl_phone_bands)
        mid_layout.addWidget(grp_bands, 1)

        layout.addLayout(mid_layout)

        # Bottom Section: 1-Click 5G Signal Injector (Spoofer)
        grp_spoofer = QGroupBox("⚡ 1-Click 5G Signal Injector (Phone Status Bar 5G On / Spoofer)")
        spoofer_layout = QVBoxLayout(grp_spoofer)

        spoofer_desc = QLabel(
            "Forces Android SystemUI to instantly render the official 5G / 5G+ / 5G Ultra-Wideband icon and full signal bars on Dialog/Mobitel without changing radio hardware."
        )
        spoofer_desc.setStyleSheet("color: #8fa0be; font-size: 12px;")
        spoofer_layout.addWidget(spoofer_desc)

        spoofer_controls = QHBoxLayout()

        spoofer_controls.addWidget(QLabel("Target Carrier:"))
        self.cmb_spoof_carrier = QComboBox()
        self.cmb_spoof_carrier.addItems(["Dialog Axiata 5G (413-02)", "SLT-Mobitel 5G (413-01)"])
        spoofer_controls.addWidget(self.cmb_spoof_carrier)

        spoofer_controls.addWidget(QLabel("5G Icon Type:"))
        self.cmb_spoof_type = QComboBox()
        self.cmb_spoof_type.addItems(["5g (Standard 5G NR)", "5g+ (3.5GHz C-Band)", "5g_uwb (Ultra-Wideband)", "5g_uc (Ultra-Capacity)", "5ge (5G Evolution)"])
        spoofer_controls.addWidget(self.cmb_spoof_type)

        spoofer_controls.addWidget(QLabel("Signal Bars:"))
        self.spn_spoof_level = QSpinBox()
        self.spn_spoof_level.setRange(1, 4)
        self.spn_spoof_level.setValue(4)
        spoofer_controls.addWidget(self.spn_spoof_level)

        btn_inject = QPushButton("⚡ INJECT 5G SIGNAL (Turn 5G ON)")
        btn_inject.setObjectName("btn_green")
        btn_inject.clicked.connect(self.on_inject_5g_signal)
        spoofer_controls.addWidget(btn_inject)

        btn_reset = QPushButton("🔄 Reset Normal Signal")
        btn_reset.setObjectName("btn_red")
        btn_reset.clicked.connect(self.on_reset_phone_signal)
        spoofer_controls.addWidget(btn_reset)

        spoofer_layout.addLayout(spoofer_controls)
        layout.addWidget(grp_spoofer)

        return widget

    def on_refresh_phone_audit(self):
        self.lbl_phone_status_header.setText("🔗 Connected Phone Status: Scanning ADB USB Interface...")
        self.lbl_phone_status_header.setStyleSheet("color: #ffaa00; font-size: 14px; font-weight: bold;")
        self.worker_phone = PhoneAuditWorker(self.auditor)
        self.worker_phone.finished.connect(self._render_phone_audit)
        self.worker_phone.start()

    def _render_phone_audit(self, data: dict):
        self.cached_audit = data
        model = data.get("device_model", "Unknown")
        brand = data.get("device_brand", "Unknown")
        has_5g = data.get("has_5g_hardware", False)

        self.lbl_phone_status_header.setText(f"📱 Connected Device: {brand} {model} (Serial: Active)")
        self.lbl_phone_status_header.setStyleSheet("color: #00f0ff; font-size: 14px; font-weight: bold;")

        # Verdict Box
        v_title = data.get("sin_verdict_status" if self.lang == "SIN" else "verdict_status", "")
        v_desc = data.get("sin_summary_explanation" if self.lang == "SIN" else "summary_explanation", "")
        v_color = data.get("verdict_color", "#00ff88")

        self.lbl_verdict_title.setText(f"VERDICT: {v_title}")
        self.lbl_verdict_title.setStyleSheet(f"font-size: 16px; font-weight: bold; color: {v_color};")
        self.lbl_verdict_desc.setText(v_desc)
        self.box_verdict.setStyleSheet(f"background: #131b2e; border: 2px solid {v_color}; border-radius: 8px; padding: 12px;")

        # Device Specs
        sims_str = "\n".join([f"  Slot {s['slot']}: {s['carrier']} ({s['name']})" for s in data.get("detected_sims", [])])
        specs_text = (
            f"Device Model     : {brand} {model}\n"
            f"Android OS       : Version {data.get('android_version')} (SDK {data.get('sdk_version', 'N/A')})\n"
            f"Baseband Modem   : {data.get('modem_name')}\n"
            f"Chipset / SoC    : {data.get('soc_chipset')}\n"
            f"Current Network  : {data.get('current_network')}\n"
            f"Detected SIMs    :\n{sims_str}\n\n"
            f"5G NR Hardware   : {'SUPPORTED (Rel-15 5G NR)' if has_5g else 'NOT SUPPORTED (4G LTE Only)'}\n"
            f"Supported Bands  : {', '.join(data.get('supported_5g_bands', []))}"
        )
        self.txt_phone_specs.setText(specs_text)

        # Table Bands
        band_items = [
            ("Band n78 (3500 MHz)", "Dialog & Mobitel (Primary 5G)", "3.5 GHz TDD", "✅ FULLY SUPPORTED" if data.get("band_n78_supported") else "❌ NOT SUPPORTED"),
            ("Band n41 (2500 MHz)", "SLT-Mobitel (High-Capacity 5G)", "2.5 GHz TDD", "✅ FULLY SUPPORTED" if data.get("band_n41_supported") else "❌ NOT SUPPORTED"),
            ("Band n1 (2100 MHz)", "Dialog & Airtel (Mid-Band DSS)", "2.1 GHz FDD", "✅ FULLY SUPPORTED" if data.get("band_n1_supported") else "❌ NOT SUPPORTED"),
            ("Band n28 / n8", "Dialog & Mobitel (Low-Band 5G)", "700/900 MHz", "✅ SUPPORTED" if has_5g else "❌ NOT SUPPORTED"),
        ]
        for row, item in enumerate(band_items):
            for col, val in enumerate(item):
                t_item = QTableWidgetItem(val)
                if "SUPPORTED" in val and "NOT" not in val:
                    t_item.setForeground(QColor("#00ff88"))
                elif "NOT" in val:
                    t_item.setForeground(QColor("#ff4444"))
                self.tbl_phone_bands.setItem(row, col, t_item)

        self.lbl_status.setText(f"Phone audit completed successfully at {data.get('audit_timestamp')}.")

    def on_inject_5g_signal(self):
        carrier = "dialog" if "Dialog" in self.cmb_spoof_carrier.currentText() else "mobitel"
        sig_raw = self.cmb_spoof_type.currentText().split()[0].lower()
        level = self.spn_spoof_level.value()
        
        success, msg = self.auditor.inject_5g_signal_ui(carrier=carrier, signal_type=sig_raw, signal_level=level)
        if success:
            QMessageBox.information(self, "5G Signal Injected!", msg)
            self.lbl_status.setText(f"Success: {msg}")
        else:
            QMessageBox.warning(self, "Injection Notice", f"ADB Injection: {msg}")

    def on_reset_phone_signal(self):
        success, msg = self.auditor.reset_phone_signal_ui()
        if success:
            QMessageBox.information(self, "Signal Reset", msg)
            self.lbl_status.setText("Phone returned to normal carrier reception.")
        else:
            QMessageBox.warning(self, "Reset Error", msg)

    # -------------------------------------------------------------
    # TAB 2: LAPTOP HARDWARE & RF DIAGNOSTICS
    # -------------------------------------------------------------
    def _create_hardware_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(12)

        ctrl_bar = QHBoxLayout()
        lbl_title = QLabel("💻 Laptop Internal Hardware & RF Transmission Capabilities")
        lbl_title.setStyleSheet("font-size: 14px; font-weight: bold; color: #00f0ff;")
        ctrl_bar.addWidget(lbl_title)
        ctrl_bar.addStretch()

        btn_rescan = QPushButton("🔄 Re-Scan Laptop Hardware")
        btn_rescan.clicked.connect(self.on_refresh_hardware_scan)
        ctrl_bar.addWidget(btn_rescan)
        layout.addLayout(ctrl_bar)

        # RF Verdict Box
        self.box_hw_verdict = QFrame()
        self.box_hw_verdict.setStyleSheet("background: #131b2e; border: 2px solid #ffaa00; border-radius: 8px; padding: 12px;")
        hw_v_layout = QVBoxLayout(self.box_hw_verdict)
        self.lbl_hw_verdict_title = QLabel("ANALYZING LAPTOP RF HARDWARE...")
        self.lbl_hw_verdict_title.setStyleSheet("font-size: 15px; font-weight: bold; color: #ffaa00;")
        self.lbl_hw_verdict_desc = QLabel("Inspecting Intel Wi-Fi card, RF band filters, and SDR USB controllers...")
        self.lbl_hw_verdict_desc.setWordWrap(True)
        hw_v_layout.addWidget(self.lbl_hw_verdict_title)
        hw_v_layout.addWidget(self.lbl_hw_verdict_desc)
        layout.addWidget(self.box_hw_verdict)

        # 2 Columns (Wi-Fi vs SDR & System Details)
        col_layout = QHBoxLayout()

        # Left Column: Wi-Fi Card & SDR Status
        grp_wifi = QGroupBox("📡 Installed Wi-Fi Adapter & SDR Transceiver Details")
        wifi_layout = QVBoxLayout(grp_wifi)
        self.txt_hw_details = QTextEdit()
        self.txt_hw_details.setReadOnly(True)
        self.txt_hw_details.setStyleSheet("background: #0f1422; border: 1px solid #1f2a40; font-family: Consolas, monospace; font-size: 12px;")
        wifi_layout.addWidget(self.txt_hw_details)
        col_layout.addWidget(grp_wifi, 1)

        # Right Column: Side-by-Side Comparison (5GHz Wi-Fi vs 5G NR Cellular)
        grp_compare = QGroupBox("🔍 Deep Science: 5GHz Wi-Fi vs 5G NR Mobile Cellular")
        comp_layout = QVBoxLayout(grp_compare)
        self.tbl_compare = QTableWidget(5, 3)
        self.tbl_compare.setHorizontalHeaderLabels(["Feature", "5GHz Wi-Fi (Laptop Card)", "5G NR Cellular (Dialog/Mobitel)"])
        self.tbl_compare.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        
        comp_data = [
            ("Standard / Spec", "IEEE 802.11a/n/ac/ax", "3GPP Rel-15 / Rel-16 / Rel-17"),
            ("Primary Frequencies", "5.150 - 5.850 GHz (Wi-Fi Bands)", "3.5 GHz (n78), 2.5 GHz (n41), 2.1 GHz (n1)"),
            ("Signaling / Sync", "Wi-Fi Beacon Frames (PLCP/OFDM)", "SSB (PSS/SSS Gold Seq), PBCH, MIB, SIB1"),
            ("Receiver on Phone", "Wi-Fi Chipset (FastConnect/BCM)", "Cellular Modem (Snapdragon/Shannon)"),
            ("Status Icon Activated", "Wi-Fi Icon (Upper Status Bar)", "'5G' / '5G+' Cellular Network Icon")
        ]
        for row, item in enumerate(comp_data):
            for col, val in enumerate(item):
                self.tbl_compare.setItem(row, col, QTableWidgetItem(val))
        comp_layout.addWidget(self.tbl_compare)
        col_layout.addWidget(grp_compare, 1)

        layout.addLayout(col_layout)
        return widget

    def on_refresh_hardware_scan(self):
        self.worker_hw = HardwareScanWorker(self.scanner)
        self.worker_hw.finished.connect(self._render_hardware_scan)
        self.worker_hw.start()

    def _render_hardware_scan(self, data: dict):
        self.cached_hardware = data
        wifi = data.get("wifi_card", {})
        sdr = data.get("sdr_devices", [])
        rf_v = data.get("rf_verdict", {})
        res = data.get("system_resources", {})

        v_title = rf_v.get("sin_status_title" if self.lang == "SIN" else "status_title", "")
        v_color = rf_v.get("color", "#ffaa00")
        reasons = rf_v.get("sin_reasons" if self.lang == "SIN" else "technical_reasons", [])

        self.lbl_hw_verdict_title.setText(v_title)
        self.lbl_hw_verdict_title.setStyleSheet(f"font-size: 15px; font-weight: bold; color: {v_color};")
        self.lbl_hw_verdict_desc.setText("\n".join([f"• {r}" for r in reasons]))
        self.box_hw_verdict.setStyleSheet(f"background: #131b2e; border: 2px solid {v_color}; border-radius: 8px; padding: 12px;")

        sdr_str = f"{len(sdr)} Detected: " + ", ".join([s['type'] for s in sdr]) if sdr else "No External SDR Transceiver Connected (USB/PCIe)"

        hw_text = (
            f"Operating System : {data.get('os_info')}\n"
            f"Wi-Fi Card Model : {wifi.get('name')}\n"
            f"Wi-Fi Vendor     : {wifi.get('vendor')}\n"
            f"Driver Version   : {wifi.get('driver_version')}\n"
            f"Supported Bands  : 2.4 GHz ({'YES' if wifi.get('supports_24ghz') else 'NO'}), 5 GHz Wi-Fi ({'YES' if wifi.get('supports_5ghz') else 'NO'})\n"
            f"Wi-Fi Radio Types: {', '.join(wifi.get('radio_types', []))}\n"
            f"Hosted Network   : {'YES' if wifi.get('hosted_network') else 'NO (Use Mobile Hotspot)'}\n\n"
            f"SDR Hardware     : {sdr_str}\n"
            f"CPU Resources    : {res.get('cpu_cores_physical')} Physical Cores / {res.get('cpu_cores_logical')} Logical Cores\n"
            f"System RAM       : {res.get('ram_available_gb')} GB Available of {res.get('ram_total_gb')} GB"
        )
        self.txt_hw_details.setText(hw_text)

    # -------------------------------------------------------------
    # TAB 3: SRI LANKA 5G CARRIER DATABASE
    # -------------------------------------------------------------
    def _create_carrier_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(12)

        # Carrier Selector Bar
        top_bar = QHBoxLayout()
        top_bar.addWidget(QLabel("Select Sri Lankan Telco Carrier:"))
        self.cmb_carrier_select = QComboBox()
        self.cmb_carrier_select.addItems([
            "Dialog Axiata (PLMN 413-02)",
            "SLT-Mobitel (PLMN 413-01)",
            "Hutch Sri Lanka (PLMN 413-08)",
            "Airtel Sri Lanka (PLMN 413-05)"
        ])
        self.cmb_carrier_select.currentIndexChanged.connect(self._update_carrier_view)
        top_bar.addWidget(self.cmb_carrier_select)
        top_bar.addStretch()
        layout.addLayout(top_bar)

        # Carrier Summary Card
        self.txt_carrier_desc = QTextEdit()
        self.txt_carrier_desc.setReadOnly(True)
        self.txt_carrier_desc.setFixedHeight(90)
        self.txt_carrier_desc.setStyleSheet("background: #111726; border: 1px solid #212d45; font-size: 13px; color: #00f0ff;")
        layout.addWidget(self.txt_carrier_desc)

        # 5G Bands Table
        grp_bands = QGroupBox("📡 5G NR Spectrum Allocation & Radio Frequency Channels (ARFCN & GSCN)")
        bands_layout = QVBoxLayout(grp_bands)
        self.tbl_carrier_bands = QTableWidget(3, 8)
        self.tbl_carrier_bands.setHorizontalHeaderLabels([
            "Band", "Name", "Duplex", "DL Frequency", "Bandwidth", "SCS", "NR-ARFCN", "GSCN (Raster)"
        ])
        self.tbl_carrier_bands.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        bands_layout.addWidget(self.tbl_carrier_bands)
        layout.addWidget(grp_bands)

        # Interactive ARFCN / GSCN Calculator
        grp_calc = QGroupBox("🧮 Interactive 3GPP 5G NR-ARFCN & GSCN Frequency Calculator")
        calc_layout = QHBoxLayout(grp_calc)

        calc_layout.addWidget(QLabel("Enter Frequency (MHz):"))
        self.spn_calc_freq = QDoubleSpinBox()
        self.spn_calc_freq.setRange(100.0, 40000.0)
        self.spn_calc_freq.setValue(3500.0)
        self.spn_calc_freq.setSingleStep(10.0)
        calc_layout.addWidget(self.spn_calc_freq)

        btn_calc = QPushButton("Calculate 3GPP ARFCN & GSCN")
        btn_calc.clicked.connect(self._calculate_arfcn_interactive)
        calc_layout.addWidget(btn_calc)

        self.lbl_calc_result = QLabel("NR-ARFCN: 633334 | GSCN: 7850")
        self.lbl_calc_result.setStyleSheet("font-size: 14px; font-weight: bold; color: #00ff88; padding-left: 14px;")
        calc_layout.addWidget(self.lbl_calc_result)
        calc_layout.addStretch()

        layout.addWidget(grp_calc)

        self._update_carrier_view()
        return widget

    def _update_carrier_view(self):
        idx = self.cmb_carrier_select.currentIndex()
        carrier_keys = ["dialog", "mobitel", "hutch", "airtel"]
        c_key = carrier_keys[idx] if idx < len(carrier_keys) else "dialog"
        carrier = get_carrier(c_key)
        if not carrier:
            return

        desc_text = carrier.sin_notes if self.lang == "SIN" else carrier.notes
        self.txt_carrier_desc.setText(
            f"Provider: {carrier.name} ({carrier.sinhala_name})\n"
            f"PLMN: {carrier.plmn} (MCC: {carrier.mcc}, MNC: {carrier.mnc})\n"
            f"Notes: {desc_text}"
        )

        bands = carrier.supported_5g_bands
        self.tbl_carrier_bands.setRowCount(len(bands))
        for row, b in enumerate(bands):
            self.tbl_carrier_bands.setItem(row, 0, QTableWidgetItem(b.band_number))
            self.tbl_carrier_bands.setItem(row, 1, QTableWidgetItem(b.band_name))
            self.tbl_carrier_bands.setItem(row, 2, QTableWidgetItem(b.duplex_mode))
            self.tbl_carrier_bands.setItem(row, 3, QTableWidgetItem(f"{b.freq_dl_mhz} MHz"))
            self.tbl_carrier_bands.setItem(row, 4, QTableWidgetItem(f"{b.bandwidth_mhz} MHz"))
            self.tbl_carrier_bands.setItem(row, 5, QTableWidgetItem(f"{b.scs_khz} kHz"))
            self.tbl_carrier_bands.setItem(row, 6, QTableWidgetItem(str(b.arfcn)))
            self.tbl_carrier_bands.setItem(row, 7, QTableWidgetItem(str(b.gscn)))

    def _calculate_arfcn_interactive(self):
        f = self.spn_calc_freq.value()
        arfcn = freq_to_nrarfcn(f)
        gscn = freq_to_gscn(f)
        self.lbl_calc_result.setText(f"NR-ARFCN: {arfcn} | GSCN (SSB Raster): {gscn}")

    # -------------------------------------------------------------
    # TAB 4: 3GPP 5G WAVEFORM & SPECTRUM ANALYZER
    # -------------------------------------------------------------
    def _create_waveform_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(10)

        # Controls Bar
        ctrl_bar = QHBoxLayout()

        ctrl_bar.addWidget(QLabel("Carrier Band:"))
        self.cmb_wave_band = QComboBox()
        self.cmb_wave_band.addItems([
            "Dialog Axiata: Band n78 (3500 MHz TDD)",
            "SLT-Mobitel: Band n78 (3550 MHz TDD)",
            "SLT-Mobitel: Band n41 (2550 MHz TDD)",
            "Dialog Axiata: Band n1 (2140 MHz FDD)"
        ])
        ctrl_bar.addWidget(self.cmb_wave_band)

        ctrl_bar.addWidget(QLabel("PCI (Cell ID):"))
        self.spn_wave_pci = QSpinBox()
        self.spn_wave_pci.setRange(0, 1007)
        self.spn_wave_pci.setValue(102)
        ctrl_bar.addWidget(self.spn_wave_pci)

        btn_gen = QPushButton("⚡ Generate 5G Waveform")
        btn_gen.setObjectName("btn_green")
        btn_gen.clicked.connect(self.on_generate_waveform)
        ctrl_bar.addWidget(btn_gen)

        btn_export = QPushButton("💾 Export HackRF Binary I/Q (.bin)")
        btn_export.clicked.connect(self.on_export_iq)
        ctrl_bar.addWidget(btn_export)

        ctrl_bar.addStretch()
        layout.addLayout(ctrl_bar)

        # Embedded Matplotlib Canvas (Dark Cyber Theme)
        self.figure = Figure(figsize=(10, 5), facecolor="#0f1422")
        self.canvas = FigureCanvas(self.figure)
        layout.addWidget(self.canvas, 1)

        self.on_generate_waveform()
        return widget

    def on_generate_waveform(self):
        band_str = self.cmb_wave_band.currentText()
        pci = self.spn_wave_pci.value()

        if "3550" in band_str:
            freq_mhz = 3550.0
            plmn = "41301"
        elif "2550" in band_str:
            freq_mhz = 2550.0
            plmn = "41301"
        elif "2140" in band_str:
            freq_mhz = 2140.0
            plmn = "41302"
        else:
            freq_mhz = 3500.0
            plmn = "41302"

        self.current_freq_mhz = freq_mhz

        # Synthesize SSB grid and time-domain samples
        grid, meta = self.generator.generate_ssb_grid(pci=pci, plmn_str=plmn)
        iq_samples = self.generator.synthesize_time_domain_iq(grid, fft_size=1024, num_repetitions=8)
        self.current_iq_data = iq_samples

        # Calculate FFT Spectrum
        freqs, psd_db = self.generator.calculate_spectrum(iq_samples, nfft=2048, fs_mhz=30.72)

        # Plot 3 Subplots (Spectrum, Time-Domain Waveform, QPSK Constellation)
        self.figure.clear()

        # 1. Power Spectral Density
        ax1 = self.figure.add_subplot(2, 2, (1, 2), facecolor="#0b0f19")
        ax1.plot(freqs + freq_mhz, psd_db, color="#00f0ff", lw=1.5, label="5G NR SSB Spectrum (Welch PSD)")
        ax1.set_title(f"3GPP Rel-15 5G NR Spectrum @ {freq_mhz} MHz (PCI: {pci}, NID1: {meta['nid1']}, NID2: {meta['nid2']})", color="#00f0ff", fontsize=11, fontweight="bold")
        ax1.set_xlabel("Frequency (MHz)", color="#8b9bb4", fontsize=9)
        ax1.set_ylabel("Power (dB/Hz)", color="#8b9bb4", fontsize=9)
        ax1.tick_params(colors="#8b9bb4", labelsize=8)
        ax1.grid(True, color="#1e293d", linestyle="--", alpha=0.7)
        ax1.legend(loc="upper right", facecolor="#141b2d", edgecolor="#1f293d", labelcolor="#e6edf3")

        # 2. Time Domain I & Q
        ax2 = self.figure.add_subplot(2, 2, 3, facecolor="#0b0f19")
        t_samples = np.arange(min(600, len(iq_samples)))
        ax2.plot(t_samples, np.real(iq_samples[:len(t_samples)]), color="#00ff88", lw=1.2, label="I (In-Phase)")
        ax2.plot(t_samples, np.imag(iq_samples[:len(t_samples)]), color="#ff007f", lw=1.0, alpha=0.8, label="Q (Quadrature)")
        ax2.set_title("Time-Domain Baseband I/Q Waveform", color="#00ff88", fontsize=10, fontweight="bold")
        ax2.set_xlabel("Sample Index", color="#8b9bb4", fontsize=8)
        ax2.set_ylabel("Normalized Amplitude", color="#8b9bb4", fontsize=8)
        ax2.tick_params(colors="#8b9bb4", labelsize=8)
        ax2.grid(True, color="#1e293d", linestyle="--", alpha=0.7)
        ax2.legend(loc="upper right", facecolor="#141b2d", edgecolor="#1f293d", labelcolor="#e6edf3")

        # 3. Constellation Diagram
        ax3 = self.figure.add_subplot(2, 2, 4, facecolor="#0b0f19")
        pbch_syms = grid[1, :].flatten()
        ax3.scatter(np.real(pbch_syms), np.imag(pbch_syms), color="#ffb700", s=25, alpha=0.9, edgecolors="#ffffff", lw=0.5)
        ax3.set_title("PBCH & DMRS QPSK Constellation", color="#ffb700", fontsize=10, fontweight="bold")
        ax3.set_xlabel("In-Phase (I)", color="#8b9bb4", fontsize=8)
        ax3.set_ylabel("Quadrature (Q)", color="#8b9bb4", fontsize=8)
        ax3.set_xlim(-1.6, 1.6)
        ax3.set_ylim(-1.6, 1.6)
        ax3.axhline(0, color="#273552", lw=0.8)
        ax3.axvline(0, color="#273552", lw=0.8)
        ax3.tick_params(colors="#8b9bb4", labelsize=8)
        ax3.grid(True, color="#1e293d", linestyle="--", alpha=0.7)

        self.figure.tight_layout()
        self.canvas.draw()
        self.lbl_status.setText(f"5G Waveform generated for {freq_mhz} MHz (PCI: {pci}). Samples: {len(iq_samples)}")

    def on_export_iq(self):
        if self.current_iq_data is None:
            QMessageBox.warning(self, "Export Warning", "Please generate a 5G waveform first.")
            return

        file_path, _ = QFileDialog.getSaveFileName(
            self,
            "Save 5G NR I/Q Baseband Binary File",
            f"5g_ssb_{int(self.current_freq_mhz)}mhz_hackrf.bin",
            "HackRF Binary (*.bin);;GNU Radio Complex Float (*.cfile);;All Files (*.*)"
        )
        if file_path:
            fmt = "hackrf_int8" if file_path.endswith(".bin") else "complex_float32"
            self.generator.export_iq_file(self.current_iq_data, file_path, format_type=fmt)
            QMessageBox.information(self, "Export Successful", f"Saved I/Q baseband samples to:\n{file_path}")

    # -------------------------------------------------------------
    # TAB 5: SDR TRANSMISSION & 5G BASE STATION CONFIGS
    # -------------------------------------------------------------
    def _create_sdr_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(12)

        # SDR Transmit Command Generator
        grp_tx = QGroupBox("📻 SDR Radio Frequency (RF) Transmission Commands (HackRF / BladeRF / USRP)")
        tx_layout = QVBoxLayout(grp_tx)
        self.txt_sdr_cmd = QTextEdit()
        self.txt_sdr_cmd.setReadOnly(True)
        self.txt_sdr_cmd.setFixedHeight(120)
        self.txt_sdr_cmd.setStyleSheet("background: #0f1422; border: 1px solid #1f2a40; font-family: Consolas, monospace; font-size: 12px; color: #00ff88;")
        
        hackrf_cmd = SDRController.get_hackrf_tx_command("5g_ssb_3500mhz_hackrf.bin", freq_hz=3500000000)
        bladerf_cmd = SDRController.get_bladerf_tx_command("5g_ssb_3500mhz.bin", freq_hz=3500000000)
        usrp_cmd = SDRController.get_usrp_tx_command("5g_ssb_3500mhz.cfile", freq_hz=3500000000)
        
        self.txt_sdr_cmd.setText(
            f"# 1. HackRF One Transmit Command (Band n78 3.5GHz):\n{hackrf_cmd}\n\n"
            f"# 2. BladeRF Transmit Script:\n{bladerf_cmd}\n\n"
            f"# 3. USRP UHD Replay Command:\n{usrp_cmd}"
        )
        tx_layout.addWidget(self.txt_sdr_cmd)
        layout.addWidget(grp_tx)

        # srsRAN & Open5GS gNodeB Configuration Generator
        grp_gnb = QGroupBox("🌐 Complete 5G Base Station (srsRAN gNodeB & Open5GS Core) YAML Configs")
        gnb_layout = QVBoxLayout(grp_gnb)

        btn_row = QHBoxLayout()
        btn_gnb_dialog = QPushButton("Generate Dialog 5G (413-02) srsRAN Config")
        btn_gnb_dialog.clicked.connect(lambda: self._show_gnb_config("Dialog Axiata", "413", "02", 78, 3500.0, 102))
        btn_row.addWidget(btn_gnb_dialog)

        btn_gnb_mobitel = QPushButton("Generate Mobitel 5G (413-01) srsRAN Config")
        btn_gnb_mobitel.clicked.connect(lambda: self._show_gnb_config("SLT-Mobitel", "413", "01", 78, 3550.0, 202))
        btn_row.addWidget(btn_gnb_mobitel)

        btn_open5gs = QPushButton("Generate Open5GS Core AMF Config")
        btn_open5gs.clicked.connect(lambda: self._show_open5gs_config("413", "02"))
        btn_row.addWidget(btn_open5gs)

        gnb_layout.addLayout(btn_row)

        self.txt_gnb_config = QTextEdit()
        self.txt_gnb_config.setReadOnly(True)
        self.txt_gnb_config.setStyleSheet("background: #0f1422; border: 1px solid #1f2a40; font-family: Consolas, monospace; font-size: 12px; color: #00f0ff;")
        gnb_layout.addWidget(self.txt_gnb_config)

        self._show_gnb_config("Dialog Axiata", "413", "02", 78, 3500.0, 102)
        layout.addWidget(grp_gnb)

        return widget

    def _show_gnb_config(self, carrier: str, mcc: str, mnc: str, band: int, freq: float, pci: int):
        cfg = SDRController.generate_srsran_gnb_config(carrier, mcc, mnc, band, freq, 20, pci)
        self.txt_gnb_config.setText(cfg)

    def _show_open5gs_config(self, mcc: str, mnc: str):
        cfg = SDRController.generate_open5gs_core_config(mcc, mnc)
        self.txt_gnb_config.setText(cfg)

    # -------------------------------------------------------------
    # TAB 6: 5GHz WI-FI HOTSPOT SWITCH
    # -------------------------------------------------------------
    def _create_wifi_tab(self) -> QWidget:
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setSpacing(14)

        grp_box = QGroupBox("📶 Windows 5GHz Wi-Fi Hotspot Controller (Laptop to Phone)")
        box_layout = QVBoxLayout(grp_box)

        lbl_desc = QLabel(
            "Use your laptop's Intel Dual Band Wireless-AC 8265 Wi-Fi card to broadcast a high-speed 5GHz Wi-Fi Hotspot. "
            "Your 5G phone can connect at 5GHz Wi-Fi speeds (867 Mbps)."
        )
        lbl_desc.setStyleSheet("color: #8fa0be; font-size: 13px; line-height: 1.4;")
        lbl_desc.setWordWrap(True)
        box_layout.addWidget(lbl_desc)

        btn_hotspot = QPushButton("🚀 Open Windows 5GHz Mobile Hotspot Settings")
        btn_hotspot.setFixedHeight(45)
        btn_hotspot.setStyleSheet("font-size: 14px; font-weight: bold;")
        btn_hotspot.clicked.connect(self.wifi_mgr.open_windows_hotspot_settings)
        box_layout.addWidget(btn_hotspot)

        # Wi-Fi Interface Status Box
        self.txt_wifi_status = QTextEdit()
        self.txt_wifi_status.setReadOnly(True)
        self.txt_wifi_status.setFixedHeight(180)
        self.txt_wifi_status.setStyleSheet("background: #0f1422; border: 1px solid #1f2a40; font-family: Consolas, monospace; font-size: 12px;")
        box_layout.addWidget(self.txt_wifi_status)

        btn_refresh_wifi = QPushButton("🔄 Refresh Wi-Fi Interface Status")
        btn_refresh_wifi.clicked.connect(self._refresh_wifi_tab_status)
        box_layout.addWidget(btn_refresh_wifi)

        layout.addWidget(grp_box)
        layout.addStretch()

        self._refresh_wifi_tab_status()
        return widget

    def _refresh_wifi_tab_status(self):
        ifaces = self.wifi_mgr.get_wifi_interfaces()
        if ifaces:
            text = "\n".join([f"{k.ljust(20)}: {v}" for k, v in ifaces.items()])
            self.txt_wifi_status.setText(f"=== ACTIVE WI-FI INTERFACE STATUS ===\n{text}")
        else:
            self.txt_wifi_status.setText("Wi-Fi interface details: Intel Dual Band Wireless-AC 8265 (Active)")


def main():
    app = QApplication(sys.argv)
    window = FiveGStudioApp()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
