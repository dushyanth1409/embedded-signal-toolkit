"""Unit tests — run with: python -m pytest tests/"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
import pytest
from python.filters.fir import FIRFilter
from python.filters.iir import IIRFilter
from python.filters.moving_average import MovingAverageFilter
from python.filters.fft_analyzer import FFTAnalyzer
from python.utils.signal_gen import multi_tone

SR = 1000.0

def test_fir_attenuates_high_freq():
    t, sig = multi_tone([10, 300], SR, 1.0, noise_std=0.0)
    out = FIRFilter(cutoff_hz=50, sample_rate=SR, num_taps=51).apply(sig)
    fft = FFTAnalyzer(SR)
    freqs, mag = fft.analyze(out)
    assert mag[np.argmin(np.abs(freqs - 300))] < -20

def test_iir_lowpass():
    t, sig = multi_tone([5, 400], SR, 1.0, noise_std=0.0)
    out = IIRFilter(cutoff_hz=50, sample_rate=SR).apply(sig)
    fft = FFTAnalyzer(SR)
    freqs, mag = fft.analyze(out)
    assert mag[np.argmin(np.abs(freqs - 400))] < -20

def test_moving_average_dc():
    ma = MovingAverageFilter(window=10)
    assert np.allclose(ma.apply(np.ones(100) * 5.0)[10:], 5.0, atol=1e-6)

def test_fir_export_c():
    c = FIRFilter(cutoff_hz=100, sample_rate=SR, num_taps=15).export_coeffs_c()
    assert "FIR_NUM_TAPS" in c and "FIR_COEFFS" in c

def test_fft_dominant_freq():
    t = np.arange(0, 1.0, 1.0/SR)
    sig = np.sin(2 * np.pi * 50 * t)
    top = FFTAnalyzer(SR).dominant_frequencies(sig, top_n=1)
    assert abs(top[0][0] - 50) < 2
