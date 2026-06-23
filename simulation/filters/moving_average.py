"""
Moving Average Filters
-----------------------
Simple Moving Average (SMA) and Exponential Moving Average (EMA).
Both have streaming (one sample at a time) and batch modes.
"""

import numpy as np
from collections import deque


class MovingAverage:
    def __init__(self, mode: str = "simple", window: int = 10, alpha: float = 0.1):
        """
        Parameters
        ----------
        mode   : 'simple' (SMA) or 'exponential' (EMA)
        window : Window size for SMA
        alpha  : Smoothing factor for EMA — higher = faster response
        """
        self.mode = mode
        self.window = window
        self.alpha = alpha
        self._buffer = deque(maxlen=window)
        self._ema = None

    def reset(self):
        self._buffer.clear()
        self._ema = None

    def update(self, sample: float) -> float:
        """Process one sample."""
        if self.mode == "exponential":
            if self._ema is None:
                self._ema = sample
            else:
                self._ema = self.alpha * sample + (1 - self.alpha) * self._ema
            return self._ema
        else:
            self._buffer.append(sample)
            return float(np.mean(self._buffer))

    def apply(self, signal: np.ndarray) -> np.ndarray:
        """Apply to full signal array."""
        self.reset()
        return np.array([self.update(s) for s in signal])

    def export_coeffs_c(self) -> str:
        if self.mode == "exponential":
            return (
                f"/* EMA filter — alpha = {self.alpha}f */\n"
                f"static const float EMA_ALPHA = {self.alpha}f;\n"
                f"/* Usage: ema = EMA_ALPHA * new_sample + (1 - EMA_ALPHA) * ema; */"
            )
        else:
            return (
                f"/* SMA filter — window = {self.window} */\n"
                f"#define SMA_WINDOW {self.window}\n"
                f"static float sma_buf[SMA_WINDOW] = {{0}};\n"
                f"static uint8_t sma_idx = 0;"
            )
