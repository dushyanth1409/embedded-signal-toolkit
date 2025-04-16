"""FIR Filter — windowed sinc design"""
import numpy as np
from scipy.signal import firwin, freqz

class FIRFilter:
    def __init__(self, cutoff_hz, sample_rate, num_taps=31,
                 filter_type="lowpass", window="hamming"):
        self.sample_rate = sample_rate
        self.num_taps = num_taps
        self.filter_type = filter_type
        nyq = sample_rate / 2.0
        cutoff_norm = (
            [f / nyq for f in cutoff_hz]
            if isinstance(cutoff_hz, list) else cutoff_hz / nyq
        )
        pass_zero = filter_type in ("lowpass", "bandstop")
        self.coeffs = firwin(num_taps, cutoff_norm, window=window, pass_zero=pass_zero)
        self._buf = np.zeros(num_taps)

    def reset(self):
        self._buf[:] = 0.0

    def update(self, sample: float) -> float:
        self._buf = np.roll(self._buf, 1)
        self._buf[0] = sample
        return float(np.dot(self.coeffs, self._buf))

    def apply(self, signal: np.ndarray) -> np.ndarray:
        self.reset()
        return np.array([self.update(s) for s in signal])

    def export_coeffs_c(self) -> str:
        lines = [f"/* FIR {self.filter_type} — {self.num_taps} taps */",
                 f"#define FIR_NUM_TAPS {self.num_taps}"]
        vals = ", ".join(f"{c:.8f}f" for c in self.coeffs)
        lines.append(f"static const float FIR_COEFFS[FIR_NUM_TAPS] = {{{vals}}};")
        return "\n".join(lines)

    def frequency_response(self):
        w, h = freqz(self.coeffs, worN=2048, fs=self.sample_rate)
        return w, 20 * np.log10(np.abs(h) + 1e-12)

    def apply_realtime(self, signal: np.ndarray) -> np.ndarray:
        """Apply filter without resetting state — for streaming use."""
        return np.array([self.update(s) for s in signal])
