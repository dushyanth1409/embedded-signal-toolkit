"""
Signal Generator
-----------------
Generates test signals for filter evaluation.
"""

import numpy as np


def sine(freq: float, duration: float, sample_rate: float = 1000.0,
         amplitude: float = 1.0, phase: float = 0.0) -> tuple:
    t = np.arange(0, duration, 1.0 / sample_rate)
    return t, amplitude * np.sin(2 * np.pi * freq * t + phase)


def square(freq: float, duration: float, sample_rate: float = 1000.0) -> tuple:
    t = np.arange(0, duration, 1.0 / sample_rate)
    return t, np.sign(np.sin(2 * np.pi * freq * t))


def noisy_sine(freq: float, duration: float, sample_rate: float = 1000.0,
               noise_std: float = 0.3, seed: int = 42) -> tuple:
    rng = np.random.default_rng(seed)
    t, s = sine(freq, duration, sample_rate)
    return t, s + rng.normal(0, noise_std, len(t))


def multi_tone(freqs: list, duration: float, sample_rate: float = 1000.0,
               noise_std: float = 0.1, seed: int = 42) -> tuple:
    """Superposition of multiple sine waves + noise."""
    rng = np.random.default_rng(seed)
    t = np.arange(0, duration, 1.0 / sample_rate)
    signal = sum(np.sin(2 * np.pi * f * t) for f in freqs)
    signal += rng.normal(0, noise_std, len(t))
    return t, signal
