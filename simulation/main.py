"""
Embedded Signal Toolkit — Main Runner
---------------------------------------
Demonstrates all filters on a noisy multi-tone signal.

Usage:
    python simulation/main.py
    python simulation/main.py --export-coeffs --cutoff 0.1 --taps 51
"""

import argparse
import sys
from pathlib import Path

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec

sys.path.insert(0, str(Path(__file__).parent.parent))

from simulation.filters.fir import FIRFilter
from simulation.filters.iir import IIRFilter
from simulation.filters.moving_average import MovingAverage
from simulation.filters.fft_analysis import FFTAnalysis
from simulation.utils.signal_generator import multi_tone


def run(args):
    SAMPLE_RATE = 1000.0
    DURATION    = 1.0

    # Signal: 10 Hz signal + 150 Hz noise
    t, signal = multi_tone([10, 150], duration=DURATION,
                            sample_rate=SAMPLE_RATE, noise_std=0.3)

    if args.export_coeffs:
        fir = FIRFilter(cutoff=args.cutoff * SAMPLE_RATE / 2,
                        num_taps=args.taps,
                        filter_type="lowpass",
                        sample_rate=SAMPLE_RATE)
        print(fir.export_coeffs_c())
        return

    # Run all filters
    fir = FIRFilter(cutoff=50.0, num_taps=51, filter_type="lowpass",
                    sample_rate=SAMPLE_RATE)
    iir = IIRFilter(cutoff=50.0, order=4, filter_type="lowpass",
                    sample_rate=SAMPLE_RATE)
    sma = MovingAverage(mode="simple", window=20)
    ema = MovingAverage(mode="exponential", alpha=0.15)

    fir_out = fir.apply(signal)
    iir_out = iir.apply(signal)
    sma_out = sma.apply(signal)
    ema_out = ema.apply(signal)

    # FFT of original
    fft = FFTAnalysis(sample_rate=SAMPLE_RATE)
    freqs, mag = fft.compute(signal)
    peaks = fft.peak_frequencies(n_peaks=3)
    print("Top frequency peaks:")
    for f, m in peaks:
        print(f"  {f:.1f} Hz  (magnitude={m:.3f})")

    # Plot
    fig = plt.figure(figsize=(14, 10))
    fig.suptitle("Embedded Signal Toolkit — Filter Comparison", fontsize=13, fontweight="bold")
    gs = gridspec.GridSpec(3, 2, hspace=0.5, wspace=0.35)

    colors = {"FIR": "#2196F3", "IIR": "#4CAF50", "SMA": "#FF9800", "EMA": "#9C27B0"}

    ax0 = fig.add_subplot(gs[0, :])
    ax0.plot(t, signal, color="gray", linewidth=0.6, alpha=0.7, label="Noisy input")
    ax0.set_title("Input Signal (10 Hz + 150 Hz noise)")
    ax0.set_xlabel("Time (s)"); ax0.set_ylabel("Amplitude")
    ax0.legend(); ax0.grid(True, alpha=0.3)

    for idx, (name, out) in enumerate(
        [("FIR", fir_out), ("IIR", iir_out), ("SMA", sma_out), ("EMA", ema_out)]
    ):
        ax = fig.add_subplot(gs[1 + idx // 2, idx % 2])
        ax.plot(t, signal, color="gray", linewidth=0.5, alpha=0.4)
        ax.plot(t, out, color=colors[name], linewidth=1.2, label=name)
        ax.set_title(f"{name} Filter")
        ax.set_xlabel("Time (s)"); ax.set_ylabel("Amplitude")
        ax.legend(); ax.grid(True, alpha=0.3)

    plt.tight_layout()
    plt.show()


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--export-coeffs", action="store_true")
    p.add_argument("--cutoff",        type=float, default=0.1)
    p.add_argument("--taps",          type=int,   default=51)
    run(p.parse_args())


if __name__ == "__main__":
    main()
