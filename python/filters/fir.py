"""
FIR Filter (Finite Impulse Response)
--------------------------------------
Designs and applies a linear-phase FIR filter using a windowed sinc method.
Coefficients can be exported for use in the C firmware implementation.

Parameters
----------
cutoff_hz   : float   Cutoff frequency in Hz
sample_rate : float   Sampling rate in Hz
num_taps    : int     Filter order + 1 (odd number recommended)
filter_type : str     'lowpass', 'highpass', 'bandpass', 'bandstop'
window      : str     'hamming', 'hann', 'blackman', 'rectangular'
"""

import numpy as np
from scipy.signal import firwin, freqz


class FIRFilter:
    def __init__(
        self,
        cutoff_hz: float | list,
        sample_rate: float,
        num_taps: int = 31,
        filter_type: str = "lowpass",
        window: str = "hamming",
    ):
        self.sample_rate = sample_rate
        self.num_taps = num_taps
        self.filter_type = filter_type

        nyq = sample_rate / 2.0
        cutoff_norm = (
            [f / nyq for f in cutoff_hz]
            if isinstance(cutoff_hz, list)
            else cutoff_hz / nyq
        )

        pass_zero = filter_type in ("lowpass", "bandstop")
        self.coeffs = firwin(num_taps, cutoff_norm, window=window, pass_zero=pass_zero)

        # Ring buffer for sample history
        self._buf = np.zeros(num_taps)

    def reset(self):
        self._buf[:] = 0.0

    def update(self, sample: float) -> float:
        """Process one sample."""
        self._buf = np.roll(self._buf, 1)
        self._buf[0] = sample
        return float(np.dot(self.coeffs, self._buf))

    def apply(self, signal: np.ndarray) -> np.ndarray:
        """Apply filter to a full signal array."""
        self.reset()
        return np.array([self.update(s) for s in signal])

    def export_coeffs_c(self) -> str:
        """Export coefficients as a C array for firmware use."""
        lines = [f"/* FIR {self.filter_type} coefficients — {self.num_taps} taps */"]
        lines.append(f"#define FIR_NUM_TAPS {self.num_taps}")
        vals = ", ".join(f"{c:.8f}f" for c in self.coeffs)
        lines.append(f"static const float FIR_COEFFS[FIR_NUM_TAPS] = {{{vals}}};")
        return "\n".join(lines)

    def frequency_response(self) -> tuple[np.ndarray, np.ndarray]:
        """Return frequency and magnitude response arrays."""
        w, h = freqz(self.coeffs, worN=2048, fs=self.sample_rate)
        return w, 20 * np.log10(np.abs(h) + 1e-12)
