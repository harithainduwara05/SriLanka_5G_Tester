"""
signal_generator.py
3GPP Rel-15 5G NR Synchronization Signal Block (SSB) & Baseband I/Q Waveform Synthesizer.
Generates compliant PSS (m-sequence), SSS (Gold sequence), PBCH & DMRS QPSK symbols,
OFDM time-domain baseband signals, frequency spectrum FFT, and exports HackRF/SDR I/Q binary files.
"""

import numpy as np
import scipy.signal
import struct
import os
from typing import Tuple, Dict, Any

class SignalGenerator5G:
    def __init__(self):
        pass

    @staticmethod
    def generate_pss(nid2: int) -> np.ndarray:
        """
        Generate 3GPP 5G NR Primary Synchronization Signal (PSS) sequence.
        3GPP TS 38.211 Section 7.4.2.2.
        Length: 127 symbols (m-sequence).
        """
        assert nid2 in [0, 1, 2], "N_ID_2 must be 0, 1, or 2"
        
        # Generator polynomial: x^7 + x^4 + 1
        x = np.zeros(127 + 7, dtype=int)
        x[0:7] = [0, 1, 1, 0, 1, 1, 1]
        
        for i in range(127):
            x[i + 7] = (x[i + 4] + x[i]) % 2
            
        m = (np.arange(127) + 43 * nid2) % 127
        d_pss = 1.0 - 2.0 * x[m]
        return d_pss.astype(np.complex64)

    @staticmethod
    def generate_sss(nid1: int, nid2: int) -> np.ndarray:
        """
        Generate 3GPP 5G NR Secondary Synchronization Signal (SSS) sequence.
        3GPP TS 38.211 Section 7.4.2.3.
        Length: 127 symbols (Gold sequence).
        """
        assert 0 <= nid1 <= 335, "N_ID_1 must be between 0 and 335"
        assert nid2 in [0, 1, 2], "N_ID_2 must be 0, 1, or 2"
        
        m0 = 15 * (nid1 // 112) + 5 * nid2
        m1 = nid1 % 112
        
        # Sequence x0
        x0 = np.zeros(127 + 7, dtype=int)
        x0[0:7] = [1, 0, 0, 0, 0, 0, 0]
        for i in range(127):
            x0[i + 7] = (x0[i + 4] + x0[i]) % 2
            
        # Sequence x1
        x1 = np.zeros(127 + 7, dtype=int)
        x1[0:7] = [1, 0, 0, 0, 0, 0, 0]
        for i in range(127):
            x1[i + 7] = (x1[i + 1] + x1[i]) % 2
            
        idx0 = (np.arange(127) + m0) % 127
        idx1 = (np.arange(127) + m1) % 127
        
        d_sss = (1.0 - 2.0 * x0[idx0]) * (1.0 - 2.0 * x1[idx1])
        return d_sss.astype(np.complex64)

    def generate_ssb_grid(self, pci: int, plmn_str: str = "41302") -> Tuple[np.ndarray, Dict[str, Any]]:
        """
        Construct the 4-OFDM symbol by 240-subcarrier 5G NR SSB Resource Grid.
        Symbol 0: PSS (subcarriers 56..182)
        Symbol 1: PBCH + DMRS (subcarriers 0..239)
        Symbol 2: SSS (subcarriers 56..182) + PBCH (0..47, 192..239)
        Symbol 3: PBCH + DMRS (subcarriers 0..239)
        """
        nid2 = pci % 3
        nid1 = pci // 3
        
        grid = np.zeros((4, 240), dtype=np.complex64)
        
        # 1. PSS
        pss = self.generate_pss(nid2)
        grid[0, 56:183] = pss
        
        # 2. SSS
        sss = self.generate_sss(nid1, nid2)
        grid[2, 56:183] = sss
        
        # 3. PBCH & DMRS pseudo-random QPSK payload (representing MIB & Carrier info)
        np.random.seed(pci + int(plmn_str[-2:] if len(plmn_str) >= 2 else 1))
        
        # Symbol 1: PBCH
        qpsk_sym1 = (np.random.choice([-1, 1], size=240) + 1j * np.random.choice([-1, 1], size=240)) / np.sqrt(2)
        grid[1, :] = qpsk_sym1.astype(np.complex64)
        
        # Symbol 2: PBCH sides
        qpsk_sym2_left = (np.random.choice([-1, 1], size=48) + 1j * np.random.choice([-1, 1], size=48)) / np.sqrt(2)
        qpsk_sym2_right = (np.random.choice([-1, 1], size=48) + 1j * np.random.choice([-1, 1], size=48)) / np.sqrt(2)
        grid[2, 0:48] = qpsk_sym2_left.astype(np.complex64)
        grid[2, 192:240] = qpsk_sym2_right.astype(np.complex64)
        
        # Symbol 3: PBCH
        qpsk_sym3 = (np.random.choice([-1, 1], size=240) + 1j * np.random.choice([-1, 1], size=240)) / np.sqrt(2)
        grid[3, :] = qpsk_sym3.astype(np.complex64)
        
        meta = {
            "pci": pci,
            "nid1": nid1,
            "nid2": nid2,
            "total_subcarriers": 240,
            "ofdm_symbols": 4,
            "bandwidth_rbs": 20
        }
        return grid, meta

    def synthesize_time_domain_iq(
        self,
        grid: np.ndarray,
        fft_size: int = 1024,
        cp_length: int = 72,
        num_repetitions: int = 10
    ) -> np.ndarray:
        """
        Synthesize time-domain continuous baseband I/Q waveform via IFFT with Cyclic Prefix.
        """
        num_symbols, subcarriers = grid.shape
        time_symbols = []
        
        # Center the 240 subcarriers inside the FFT window
        start_idx = (fft_size - subcarriers) // 2
        
        for s in range(num_symbols):
            freq_data = np.zeros(fft_size, dtype=np.complex64)
            freq_data[start_idx : start_idx + subcarriers] = grid[s, :]
            
            # IFFT
            td_sym = np.fft.ifft(np.fft.ifftshift(freq_data)) * np.sqrt(fft_size)
            # Add Cyclic Prefix
            cp = td_sym[-cp_length:]
            td_with_cp = np.concatenate([cp, td_sym])
            time_symbols.append(td_with_cp)
            
        burst = np.concatenate(time_symbols)
        # Repeat burst for continuous SDR streaming
        repeated_iq = np.tile(burst, num_repetitions)
        # Normalize amplitude to prevent SDR clipping
        max_amp = np.max(np.abs(repeated_iq))
        if max_amp > 0:
            repeated_iq = 0.85 * (repeated_iq / max_amp)
            
        return repeated_iq.astype(np.complex64)

    def calculate_spectrum(self, iq_samples: np.ndarray, nfft: int = 2048, fs_mhz: float = 30.72) -> Tuple[np.ndarray, np.ndarray]:
        """
        Compute Power Spectral Density (PSD / FFT) in dB.
        """
        freqs, psd = scipy.signal.welch(
            iq_samples,
            fs=fs_mhz,
            nperseg=nfft,
            return_onesided=False,
            scaling='density'
        )
        freqs = np.fft.fftshift(freqs)
        psd = np.fft.fftshift(psd)
        psd_db = 10.0 * np.log10(np.maximum(psd, 1e-12))
        return freqs, psd_db

    def export_iq_file(self, iq_data: np.ndarray, filepath: str, format_type: str = "complex_float32") -> str:
        """
        Export generated I/Q baseband samples to binary file.
        Formats:
          - 'complex_float32': GNU Radio / USRP / MATLAB format (32-bit float I, 32-bit float Q)
          - 'hackrf_int8': HackRF One format (signed 8-bit int I, signed 8-bit int Q)
          - 'int16': BladeRF / RTL-SDR format (signed 16-bit int I, signed 16-bit int Q)
        """
        os.makedirs(os.path.dirname(os.path.abspath(filepath)), exist_ok=True)
        
        if format_type == "hackrf_int8":
            # HackRF uses interleaved signed 8-bit integers (-128 to 127)
            i_samples = np.clip(np.real(iq_data) * 127.0, -128, 127).astype(np.int8)
            q_samples = np.clip(np.imag(iq_data) * 127.0, -128, 127).astype(np.int8)
            interleaved = np.empty((iq_data.size * 2,), dtype=np.int8)
            interleaved[0::2] = i_samples
            interleaved[1::2] = q_samples
            interleaved.tofile(filepath)
        elif format_type == "int16":
            i_samples = np.clip(np.real(iq_data) * 32767.0, -32768, 32767).astype(np.int16)
            q_samples = np.clip(np.imag(iq_data) * 32767.0, -32768, 32767).astype(np.int16)
            interleaved = np.empty((iq_data.size * 2,), dtype=np.int16)
            interleaved[0::2] = i_samples
            interleaved[1::2] = q_samples
            interleaved.tofile(filepath)
        else:
            # complex float32
            iq_data.astype(np.complex64).tofile(filepath)
            
        return filepath
