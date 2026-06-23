"""
Moving Average Filter
"""
import numpy as np
from collections import deque


class MovingAverageFilter:
    def __init__(self, window: int = 10):
        self.window = window
        self._buf = deque(maxlen=window)
        self._sum = 0.0

    def reset(self):
        self._buf.clear()
        self._sum = 0.0

    def update(self, sample: float) -> float:
        if len(self._buf) == self.window:
            self._sum -= self._buf[0]
        self._buf.append(sample)
        self._sum += sample
        return self._sum / len(self._buf)

    def apply(self, signal: np.ndarray) -> np.ndarray:
        self.reset()
        return np.array([self.update(s) for s in signal])
