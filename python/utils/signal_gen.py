"""Synthetic signal generator for filter testing"""
import numpy as np

def sine(freq, sample_rate, duration, amplitude=1.0):
    t = np.arange(0, duration, 1.0 / sample_rate)
    return amplitude * np.sin(2 * np.pi * freq * t)

def noisy_sine(freq, sample_rate, duration, noise_std=0.2, seed=42):
    rng = np.random.default_rng(seed)
    t = np.arange(0, duration, 1.0 / sample_rate)
    return t, np.sin(2 * np.pi * freq * t) + rng.normal(0, noise_std, len(t))

def multi_tone(freqs, sample_rate, duration, noise_std=0.1):
    """Composite signal with multiple frequency components."""
    t = np.arange(0, duration, 1.0 / sample_rate)
    signal = sum(np.sin(2 * np.pi * f * t) for f in freqs)
    signal += np.random.default_rng(0).normal(0, noise_std, len(t))
    return t, signal

def step(sample_rate, duration, step_time=0.5):
    """Step signal for filter transient response testing."""
    t = np.arange(0, duration, 1.0 / sample_rate)
    return t, np.where(t >= step_time, 1.0, 0.0)
