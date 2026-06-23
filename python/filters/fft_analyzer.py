"""
FFT Analyzer
-------------
Computes magnitude spectrum, finds dominant frequencies,
and detects harmonics. Useful for vibration analysis and motor diagnostics.
"""

import numpy as np


class FFTAnalyzer:
    def __init__(self, sample_rate: float, window: str = "hann"):
        self.sample_rate = sample_rate
        self.window_type = window

    def analyze(self, signal: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """
        Compute single-sided magnitude spectrum.

        Returns
        -------
        freqs : np.ndarray   Frequency bins in Hz
        mag   : np.ndarray   Magnitude in dB
        """
        N = len(signal)
        win = np.hanning(N) if self.window_type == "hann" else np.ones(N)
        spectrum = np.fft.rfft(signal * win)
        freqs = np.fft.rfftfreq(N, d=1.0 / self.sample_rate)
        mag = 20 * np.log10(2 * np.abs(spectrum) / N + 1e-12)
        return freqs, mag

    def dominant_frequencies(self, signal: np.ndarray, top_n: int = 5) -> list[tuple]:
        """Return top N (frequency, magnitude_dB) pairs."""
        freqs, mag = self.analyze(signal)
        idx = np.argsort(mag)[::-1][:top_n]
        return [(float(freqs[i]), float(mag[i])) for i in idx]

    def rms(self, signal: np.ndarray) -> float:
        """Root mean square of signal."""
        return float(np.sqrt(np.mean(signal ** 2)))
