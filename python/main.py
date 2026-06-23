"""
Embedded Signal Toolkit — Demo Runner
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

from python.filters.fir import FIRFilter
from python.filters.iir import IIRFilter
from python.filters.moving_average import MovingAverageFilter
from python.filters.fft_analyzer import FFTAnalyzer
from python.utils.signal_gen import multi_tone

SAMPLE_RATE = 1000.0  # Hz
DURATION = 2.0        # seconds


def main():
    # Signal: 10 Hz useful + 200 Hz noise
    t, noisy = multi_tone([10, 200], SAMPLE_RATE, DURATION, noise_std=0.3)
    clean_ref = np.sin(2 * np.pi * 10 * t)

    # Run filters
    fir = FIRFilter(cutoff_hz=50, sample_rate=SAMPLE_RATE, num_taps=51)
    iir = IIRFilter(cutoff_hz=50, sample_rate=SAMPLE_RATE, filter_type="lowpass")
    ma  = MovingAverageFilter(window=15)
    fft = FFTAnalyzer(sample_rate=SAMPLE_RATE)

    fir_out = fir.apply(noisy)
    iir_out = iir.apply(noisy)
    ma_out  = ma.apply(noisy)

    # RMSE
    print(f"{'Filter':<20} {'RMSE':>10}")
    print("-" * 32)
    for name, out in [("FIR", fir_out), ("IIR Biquad", iir_out), ("Moving Average", ma_out)]:
        rmse = np.sqrt(np.mean((out - clean_ref) ** 2))
        print(f"{name:<20} {rmse:>10.4f}")

    # FFT analysis
    print("\nDominant frequencies (noisy signal):")
    for freq, mag in fft.dominant_frequencies(noisy):
        print(f"  {freq:6.1f} Hz  {mag:6.1f} dB")

    # Export C coefficients
    print("\n--- FIR C coefficients (paste into firmware) ---")
    print(fir.export_coeffs_c()[:200], "...")

    # Plot
    fig = plt.figure(figsize=(13, 7))
    fig.suptitle("Embedded Signal Toolkit — Filter Comparison", fontweight="bold")
    gs = gridspec.GridSpec(2, 2, hspace=0.45, wspace=0.35)

    ax1 = fig.add_subplot(gs[0, :])
    ax1.plot(t, noisy, alpha=0.4, label="Noisy input", color="gray")
    ax1.plot(t, fir_out, label="FIR", color="#2196F3")
    ax1.plot(t, iir_out, label="IIR Biquad", color="#4CAF50")
    ax1.plot(t, ma_out,  label="Moving Average", color="#FF5722")
    ax1.plot(t, clean_ref, "k--", alpha=0.5, label="Clean reference")
    ax1.set_title("Time Domain"); ax1.set_xlabel("Time (s)"); ax1.legend(fontsize=8)
    ax1.grid(True, alpha=0.3)

    ax2 = fig.add_subplot(gs[1, 0])
    freqs, mag = fft.analyze(noisy)
    ax2.plot(freqs, mag, color="gray", alpha=0.7, label="Noisy")
    ax2.plot(fft.analyze(fir_out)[0], fft.analyze(fir_out)[1], color="#2196F3", label="FIR")
    ax2.set_xlim(0, 300); ax2.set_title("Frequency Domain")
    ax2.set_xlabel("Frequency (Hz)"); ax2.set_ylabel("Magnitude (dB)")
    ax2.legend(fontsize=8); ax2.grid(True, alpha=0.3)

    ax3 = fig.add_subplot(gs[1, 1])
    fw, fm = fir.frequency_response()
    iw, im = iir.frequency_response()
    ax3.plot(fw, fm, color="#2196F3", label="FIR")
    ax3.plot(iw, im, color="#4CAF50", label="IIR")
    ax3.axvline(50, color="red", linestyle="--", alpha=0.5, label="Cutoff 50Hz")
    ax3.set_xlim(0, 300); ax3.set_ylim(-80, 5)
    ax3.set_title("Filter Frequency Response")
    ax3.set_xlabel("Frequency (Hz)"); ax3.set_ylabel("Magnitude (dB)")
    ax3.legend(fontsize=8); ax3.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    main()
