"""
IIR Biquad Filter (Infinite Impulse Response)
-----------------------------------------------
Second-order IIR filter using the Direct Form II transposed structure.
Computationally efficient — only 2 state variables per stage.

Supports cascaded biquad sections (SOS) for higher-order filters.

Parameters
----------
cutoff_hz   : float   Cutoff frequency in Hz
sample_rate : float   Sampling rate in Hz
filter_type : str     'lowpass', 'highpass', 'bandpass', 'notch'
order       : int     Filter order (default 2 = single biquad)
Q           : float   Quality factor (default 0.707 = Butterworth)
"""

import numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi, sosfreqz


class IIRFilter:
    def __init__(
        self,
        cutoff_hz: float | list,
        sample_rate: float,
        filter_type: str = "lowpass",
        order: int = 2,
        Q: float = 0.707,
    ):
        self.sample_rate = sample_rate
        self.filter_type = filter_type
        nyq = sample_rate / 2.0

        if isinstance(cutoff_hz, list):
            wn = [f / nyq for f in cutoff_hz]
        else:
            wn = cutoff_hz / nyq

        btype = {"lowpass": "low", "highpass": "high",
                 "bandpass": "band", "notch": "bandstop"}.get(filter_type, "low")

        self.sos = butter(order, wn, btype=btype, output="sos")
        self.zi = sosfilt_zi(self.sos)  # initial conditions

    def reset(self):
        self.zi = sosfilt_zi(self.sos)

    def apply(self, signal: np.ndarray) -> np.ndarray:
        """Apply filter to a full signal array."""
        out, self.zi = sosfilt(self.sos, signal, zi=self.zi * signal[0])
        return out

    def update(self, sample: float) -> float:
        """Process one sample at a time (for real-time use)."""
        out, self.zi = sosfilt(self.sos, [sample], zi=self.zi)
        return float(out[0])

    def export_coeffs_c(self) -> str:
        """Export SOS coefficients as C arrays."""
        n_sections = len(self.sos)
        lines = [f"/* IIR {self.filter_type} — {n_sections} biquad section(s) */",
                 f"#define IIR_NUM_SECTIONS {n_sections}"]
        for i, sec in enumerate(self.sos):
            b0, b1, b2, a0, a1, a2 = sec
            lines.append(f"/* Section {i}: b=[{b0:.6f}, {b1:.6f}, {b2:.6f}]  "
                         f"a=[1.0, {a1:.6f}, {a2:.6f}] */")
        return "\n".join(lines)

    def frequency_response(self) -> tuple[np.ndarray, np.ndarray]:
        w, h = sosfreqz(self.sos, worN=2048, fs=self.sample_rate)
        return w, 20 * np.log10(np.abs(h) + 1e-12)
