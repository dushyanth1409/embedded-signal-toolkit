"""Synthetic signal generator for filter testing"""
import numpy as np

def sine(freq, sample_rate, duration, amplitude=1.0):
    t = np.arange(0, duration, 1.0 / sample_rate)
    return amplitude * np.sin(2 * np.pi * freq * t)

def noisy_sine(freq, sample_rate, duration, noise_std=0.2, seed=42):
    rng = np.random.default_rng(seed)
    t = np.arange(0, duration, 1.0 / sample_rate)
    return t, np.sin(2 * np.pi * freq * t) + rng.normal(0, noise_std, len(t))
