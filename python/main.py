"""Embedded Signal Toolkit — Demo Runner"""
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from python.filters.fir import FIRFilter
from python.filters.iir import IIRFilter
from python.filters.moving_average import MovingAverageFilter
from python.filters.fft_analyzer import FFTAnalyzer
from python.utils.signal_gen import multi_tone

SAMPLE_RATE = 1000.0
DURATION    = 2.0

def main():
    t, noisy = multi_tone([10, 200], SAMPLE_RATE, DURATION, noise_std=0.3)
    clean_ref = np.sin(2 * np.pi * 10 * t)

    fir = FIRFilter(cutoff_hz=50, sample_rate=SAMPLE_RATE, num_taps=51)
    iir = IIRFilter(cutoff_hz=50, sample_rate=SAMPLE_RATE)
    ma  = MovingAverageFilter(window=15)
    fft = FFTAnalyzer(sample_rate=SAMPLE_RATE)

    fir_out = fir.apply(noisy)
    iir_out = iir.apply(noisy)
    ma_out  = ma.apply(noisy)

    print(f"{'Filter':<20} {'RMSE':>10}")
    print("-" * 32)
    for name, out in [("FIR", fir_out), ("IIR Biquad", iir_out), ("Moving Avg", ma_out)]:
        rmse = np.sqrt(np.mean((out - clean_ref) ** 2))
        print(f"{name:<20} {rmse:>10.4f}")

if __name__ == "__main__":
    main()
