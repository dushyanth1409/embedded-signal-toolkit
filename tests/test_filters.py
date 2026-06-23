"""
Unit tests for all filters
Run: python -m pytest tests/
"""

import numpy as np
import pytest
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from python.filters.fir import FIRFilter
from python.filters.iir import IIRFilter
from python.filters.moving_average import MovingAverageFilter
from python.filters.fft_analyzer import FFTAnalyzer
from python.utils.signal_gen import sine, multi_tone


SR = 1000.0


def test_fir_attenuates_high_freq():
    t, sig = multi_tone([10, 300], SR, 1.0, noise_std=0.0)
    fir = FIRFilter(cutoff_hz=50, sample_rate=SR, num_taps=51)
    out = fir.apply(sig)
    fft = FFTAnalyzer(SR)
    freqs, mag = fft.analyze(out)
    mag_300 = mag[np.argmin(np.abs(freqs - 300))]
    assert mag_300 < -20, f"300 Hz not attenuated: {mag_300:.1f} dB"


def test_iir_lowpass():
    t, sig = multi_tone([5, 400], SR, 1.0, noise_std=0.0)
    iir = IIRFilter(cutoff_hz=50, sample_rate=SR)
    out = iir.apply(sig)
    fft = FFTAnalyzer(SR)
    freqs, mag = fft.analyze(out)
    mag_400 = mag[np.argmin(np.abs(freqs - 400))]
    assert mag_400 < -20


def test_moving_average_dc():
    signal = np.ones(100) * 5.0
    ma = MovingAverageFilter(window=10)
    out = ma.apply(signal)
    assert np.allclose(out[10:], 5.0, atol=1e-6)


def test_fir_export_c():
    fir = FIRFilter(cutoff_hz=100, sample_rate=SR, num_taps=15)
    c_code = fir.export_coeffs_c()
    assert "FIR_NUM_TAPS" in c_code
    assert "FIR_COEFFS" in c_code


def test_fft_dominant_freq():
    t = np.arange(0, 1.0, 1.0 / SR)
    sig = np.sin(2 * np.pi * 50 * t)
    fft = FFTAnalyzer(SR)
    top = fft.dominant_frequencies(sig, top_n=1)
    assert abs(top[0][0] - 50) < 2, f"Expected ~50 Hz, got {top[0][0]:.1f}"
