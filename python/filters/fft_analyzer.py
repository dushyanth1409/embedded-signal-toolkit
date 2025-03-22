"""FFT Analyzer — frequency spectrum and dominant frequency detection"""
import numpy as np

class FFTAnalyzer:
    def __init__(self, sample_rate: float, window: str = "hann"):
        self.sample_rate = sample_rate
        self.window_type = window

    def analyze(self, signal: np.ndarray):
        N = len(signal)
        win = np.hanning(N) if self.window_type == "hann" else np.ones(N)
        spectrum = np.fft.rfft(signal * win)
        freqs = np.fft.rfftfreq(N, d=1.0 / self.sample_rate)
        mag = 20 * np.log10(2 * np.abs(spectrum) / N + 1e-12)
        return freqs, mag

    def dominant_frequencies(self, signal: np.ndarray, top_n: int = 5):
        freqs, mag = self.analyze(signal)
        idx = np.argsort(mag)[::-1][:top_n]
        return [(float(freqs[i]), float(mag[i])) for i in idx]

    def rms(self, signal: np.ndarray) -> float:
        return float(np.sqrt(np.mean(signal ** 2)))
