"""
IIR Filter — Butterworth Design
---------------------------------
Infinite Impulse Response filter using scipy's Butterworth design.
Lower order than FIR for same sharpness, but non-linear phase.

Parameters
----------
cutoff      : float or tuple  Normalized cutoff in (0, 0.5)
order       : int             Filter order (2–8 typical for embedded)
filter_type : str             'lowpass', 'highpass', 'bandpass'
sample_rate : float           Sample rate in Hz (default: 1.0 normalized)
"""

import numpy as np
from scipy.signal import butter, sosfilt, sosfreqz, sosfilt_zi
import matplotlib.pyplot as plt


class IIRFilter:
    def __init__(
        self,
        cutoff: float | tuple,
        order: int = 4,
        filter_type: str = "lowpass",
        sample_rate: float = 1.0,
    ):
        self.cutoff = cutoff
        self.order = order
        self.filter_type = filter_type
        self.sample_rate = sample_rate
        self.sos = self._design()
        self._zi = sosfilt_zi(self.sos)
        self._zi *= 0  # zero initial conditions

    def _design(self) -> np.ndarray:
        nyq = self.sample_rate / 2.0
        if self.filter_type == "bandpass":
            low, high = self.cutoff
            wn = [low / nyq, high / nyq]
        else:
            wn = self.cutoff / nyq
        return butter(self.order, wn, btype=self.filter_type, output="sos")

    def apply(self, signal: np.ndarray) -> np.ndarray:
        """Apply filter to full signal array."""
        return sosfilt(self.sos, signal)

    def update(self, sample: float) -> float:
        """Process one sample (streaming mode)."""
        out, self._zi = sosfilt(self.sos, [sample], zi=self._zi)
        return float(out[0])

    def reset(self):
        self._zi = sosfilt_zi(self.sos) * 0

    def export_coeffs_c(self, var_name: str = "iir_sos") -> str:
        """Export second-order sections as C array."""
        lines = [f"/* IIR Butterworth {self.filter_type} order={self.order} */",
                 f"/* SOS format: [b0, b1, b2, a0, a1, a2] per section */",
                 f"static const float {var_name}[{len(self.sos)}][6] = {{"]
        for row in self.sos:
            vals = ", ".join(f"{v:.8f}f" for v in row)
            lines.append(f"    {{ {vals} }},")
        lines.append("};")
        return "\n".join(lines)

    def plot_response(self, show: bool = True):
        w, h = sosfreqz(self.sos, worN=2048)
        freq = w * self.sample_rate / (2 * np.pi)

        fig, ax = plt.subplots(figsize=(10, 4))
        ax.plot(freq, 20 * np.log10(np.abs(h) + 1e-12), color="#4CAF50")
        ax.set_xlabel("Frequency (Hz)")
        ax.set_ylabel("Magnitude (dB)")
        ax.set_ylim(-80, 5)
        ax.grid(True, alpha=0.3)
        ax.set_title(f"IIR Butterworth {self.filter_type.capitalize()} "
                     f"(order={self.order})")
        plt.tight_layout()
        if show:
            plt.show()
        return fig
