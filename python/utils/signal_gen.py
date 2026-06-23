"""
Signal Generator — synthetic test signals for filter validation
"""

import numpy as np


def sine(freq: float, sample_rate: float, duration: float, amplitude: float = 1.0) -> np.ndarray:
    t = np.arange(0, duration, 1.0 / sample_rate)
    return amplitude * np.sin(2 * np.pi * freq * t)


def noisy_sine(freq: float, sample_rate: float, duration: float,
               noise_std: float = 0.2, seed: int = 42) -> tuple[np.ndarray, np.ndarray]:
    """Returns (time, noisy_signal)."""
    rng = np.random.default_rng(seed)
    t = np.arange(0, duration, 1.0 / sample_rate)
    signal = np.sin(2 * np.pi * freq * t) + rng.normal(0, noise_std, len(t))
    return t, signal


def multi_tone(freqs: list, sample_rate: float, duration: float,
               noise_std: float = 0.1) -> tuple[np.ndarray, np.ndarray]:
    """Composite signal with multiple frequency components."""
    t = np.arange(0, duration, 1.0 / sample_rate)
    signal = sum(np.sin(2 * np.pi * f * t) for f in freqs)
    signal += np.random.default_rng(0).normal(0, noise_std, len(t))
    return t, signal


def step(sample_rate: float, duration: float, step_time: float = 0.5) -> tuple[np.ndarray, np.ndarray]:
    """Step signal — useful for testing filter transient response."""
    t = np.arange(0, duration, 1.0 / sample_rate)
    signal = np.where(t >= step_time, 1.0, 0.0)
    return t, signal
