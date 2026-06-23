"""
FFT Analysis Wrapper
---------------------
Frequency domain analysis with peak detection and spectral visualization.
"""

import numpy as np
import matplotlib.pyplot as plt


class FFTAnalysis:
    def __init__(self, sample_rate: float = 1.0):
        self.sample_rate = sample_rate
        self.freqs = None
        self.magnitude = None

    def compute(self, signal: np.ndarray, window: str = "hann") -> tuple:
        N = len(signal)
        if window == "hann":
            w = np.hanning(N)
        elif window == "hamming":
            w = np.hamming(N)
        else:
            w = np.ones(N)

        spectrum = np.fft.rfft(signal * w)
        self.freqs = np.fft.rfftfreq(N, d=1.0 / self.sample_rate)
        self.magnitude = (2.0 / N) * np.abs(spectrum)
        return self.freqs, self.magnitude

    def peak_frequencies(self, n_peaks: int = 5, threshold: float = 0.01) -> list:
        """Return top N frequency peaks above threshold."""
        if self.magnitude is None:
            raise RuntimeError("Call compute() first.")
        indices = np.argsort(self.magnitude)[::-1]
        peaks = []
        for idx in indices:
            if self.magnitude[idx] > threshold:
                peaks.append((self.freqs[idx], self.magnitude[idx]))
            if len(peaks) >= n_peaks:
                break
        return peaks

    def plot(self, show: bool = True):
        if self.magnitude is None:
            raise RuntimeError("Call compute() first.")
        fig, ax = plt.subplots(figsize=(10, 4))
        ax.plot(self.freqs, self.magnitude, color="#FF5722", linewidth=0.8)
        ax.set_xlabel("Frequency (Hz)")
        ax.set_ylabel("Magnitude")
        ax.set_title("FFT Spectrum")
        ax.grid(True, alpha=0.3)
        plt.tight_layout()
        if show:
            plt.show()
        return fig
