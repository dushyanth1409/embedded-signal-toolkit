"""IIR Biquad Filter — Direct Form II Transposed"""
import numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi, sosfreqz

class IIRFilter:
    def __init__(self, cutoff_hz, sample_rate, filter_type="lowpass",
                 order=2, Q=0.707):
        self.sample_rate = sample_rate
        self.filter_type = filter_type
        nyq = sample_rate / 2.0
        wn = [f / nyq for f in cutoff_hz] if isinstance(cutoff_hz, list) else cutoff_hz / nyq
        btype = {"lowpass": "low", "highpass": "high",
                 "bandpass": "band", "notch": "bandstop"}.get(filter_type, "low")
        self.sos = butter(order, wn, btype=btype, output="sos")
        self.zi  = sosfilt_zi(self.sos)

    def reset(self):
        self.zi = sosfilt_zi(self.sos)

    def apply(self, signal: np.ndarray) -> np.ndarray:
        out, self.zi = sosfilt(self.sos, signal, zi=self.zi * signal[0])
        return out

    def update(self, sample: float) -> float:
        out, self.zi = sosfilt(self.sos, [sample], zi=self.zi)
        return float(out[0])

    def frequency_response(self):
        w, h = sosfreqz(self.sos, worN=2048, fs=self.sample_rate)
        return w, 20 * np.log10(np.abs(h) + 1e-12)
