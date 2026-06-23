"""
FIR Filter — Windowed Sinc Design
-----------------------------------
Supports low-pass, high-pass, and band-pass filters.
Coefficients can be exported for direct use in C firmware.

Parameters
----------
cutoff      : float or tuple  Normalized cutoff frequency in (0, 0.5)
                               For band-pass: (low, high)
num_taps    : int             Number of filter taps (odd recommended)
filter_type : str             'lowpass', 'highpass', 'bandpass'
window      : str             'hamming', 'hann', 'blackman', 'rectangular'
"""

import numpy as np
from scipy.signal import firwin, lfilter, freqz
import matplotlib.pyplot as plt


class FIRFilter:
    def __init__(
        self,
        cutoff: float | tuple,
        num_taps: int = 51,
        filter_type: str = "lowpass",
        window: str = "hamming",
        sample_rate: float = 1.0,
    ):
        self.cutoff = cutoff
        self.num_taps = num_taps if num_taps % 2 != 0 else num_taps + 1
        self.filter_type = filter_type
        self.window = window
        self.sample_rate = sample_rate
        self.coeffs = self._design()
        self._buffer = np.zeros(self.num_taps)

    def _design(self) -> np.ndarray:
        nyq = self.sample_rate / 2.0
        if self.filter_type == "bandpass":
            low, high = self.cutoff
            return firwin(self.num_taps, [low / nyq, high / nyq],
                          pass_zero=False, window=self.window)
        elif self.filter_type == "highpass":
            return firwin(self.num_taps, self.cutoff / nyq,
                          pass_zero=False, window=self.window)
        else:  # lowpass
            return firwin(self.num_taps, self.cutoff / nyq, window=self.window)

    def apply(self, signal: np.ndarray) -> np.ndarray:
        """Apply filter to a full signal array (batch mode)."""
        return lfilter(self.coeffs, 1.0, signal)

    def update(self, sample: float) -> float:
        """Process one sample at a time (streaming / MCU mode)."""
        self._buffer = np.roll(self._buffer, 1)
        self._buffer[0] = sample
        return float(np.dot(self.coeffs, self._buffer))

    def reset(self):
        """Reset internal buffer (streaming mode)."""
        self._buffer = np.zeros(self.num_taps)

    def export_coeffs_c(self, var_name: str = "fir_coeffs") -> str:
        """Export coefficients as a C array literal."""
        vals = ", ".join(f"{c:.8f}f" for c in self.coeffs)
        return (
            f"/* FIR {self.filter_type} filter — {self.num_taps} taps */\n"
            f"static const float {var_name}[{self.num_taps}] = {{\n    {vals}\n}};"
        )

    def plot_response(self, show: bool = True):
        """Plot frequency and impulse response."""
        w, h = freqz(self.coeffs, worN=2048)
        freq = w * self.sample_rate / (2 * np.pi)

        fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 6))
        fig.suptitle(f"FIR {self.filter_type.capitalize()} Filter  "
                     f"(taps={self.num_taps}, window={self.window})")

        ax1.plot(freq, 20 * np.log10(np.abs(h) + 1e-12), color="#2196F3")
        ax1.set_xlabel("Frequency (Hz)")
        ax1.set_ylabel("Magnitude (dB)")
        ax1.set_ylim(-80, 5)
        ax1.grid(True, alpha=0.3)
        ax1.set_title("Frequency Response")

        ax2.stem(self.coeffs, markerfmt="C0.", basefmt="k-")
        ax2.set_xlabel("Tap index")
        ax2.set_ylabel("Amplitude")
        ax2.grid(True, alpha=0.3)
        ax2.set_title("Impulse Response (Coefficients)")

        plt.tight_layout()
        if show:
            plt.show()
        return fig
