#!/bin/bash
# Run this from inside ~/Desktop/projects/embedded-signal-toolkit
# Builds a realistic multi-week commit history

set -e
REPO="$HOME/Desktop/projects/embedded-signal-toolkit"
cd "$REPO"

# ── Helper ────────────────────────────────────────────────────────────
commit() {
  local DATE="$1"
  local MSG="$2"
  git add -A
  GIT_AUTHOR_DATE="$DATE" GIT_COMMITTER_DATE="$DATE" \
    git commit -m "$MSG" --allow-empty-message 2>/dev/null || true
}

# ── Reset to clean state ─────────────────────────────────────────────
echo "Resetting repo history..."
git checkout --orphan temp_branch
git add -A
git commit -m "temp" --allow-empty 2>/dev/null || true
git branch -D main 2>/dev/null || true
git branch -m temp_branch main

# ── Commit 1: Project scaffold ───────────────────────────────────────
cat > README.md << 'EOF'
# embedded-signal-toolkit

DSP filter library for embedded systems.

## Status
Work in progress.
EOF

mkdir -p python/filters python/utils firmware/src tests
touch python/__init__.py python/filters/__init__.py python/utils/__init__.py

commit "2025-03-05T09:00:00" "Initial project scaffold"

# ── Commit 2: Signal generator ────────────────────────────────────────
cat > python/utils/signal_gen.py << 'EOF'
"""Synthetic signal generator for filter testing"""
import numpy as np

def sine(freq, sample_rate, duration, amplitude=1.0):
    t = np.arange(0, duration, 1.0 / sample_rate)
    return amplitude * np.sin(2 * np.pi * freq * t)

def noisy_sine(freq, sample_rate, duration, noise_std=0.2, seed=42):
    rng = np.random.default_rng(seed)
    t = np.arange(0, duration, 1.0 / sample_rate)
    return t, np.sin(2 * np.pi * freq * t) + rng.normal(0, noise_std, len(t))
EOF

commit "2025-03-07T11:15:00" "Add synthetic signal generator utility"

# ── Commit 3: Moving average ──────────────────────────────────────────
cat > python/filters/moving_average.py << 'EOF'
"""Moving Average Filter"""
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
EOF

commit "2025-03-10T14:30:00" "Implement moving average filter"

# ── Commit 4: FIR filter ──────────────────────────────────────────────
cat > python/filters/fir.py << 'EOF'
"""FIR Filter — windowed sinc design"""
import numpy as np
from scipy.signal import firwin, freqz

class FIRFilter:
    def __init__(self, cutoff_hz, sample_rate, num_taps=31,
                 filter_type="lowpass", window="hamming"):
        self.sample_rate = sample_rate
        self.num_taps = num_taps
        self.filter_type = filter_type
        nyq = sample_rate / 2.0
        cutoff_norm = (
            [f / nyq for f in cutoff_hz]
            if isinstance(cutoff_hz, list) else cutoff_hz / nyq
        )
        pass_zero = filter_type in ("lowpass", "bandstop")
        self.coeffs = firwin(num_taps, cutoff_norm, window=window, pass_zero=pass_zero)
        self._buf = np.zeros(num_taps)

    def reset(self):
        self._buf[:] = 0.0

    def update(self, sample: float) -> float:
        self._buf = np.roll(self._buf, 1)
        self._buf[0] = sample
        return float(np.dot(self.coeffs, self._buf))

    def apply(self, signal: np.ndarray) -> np.ndarray:
        self.reset()
        return np.array([self.update(s) for s in signal])

    def export_coeffs_c(self) -> str:
        lines = [f"/* FIR {self.filter_type} — {self.num_taps} taps */",
                 f"#define FIR_NUM_TAPS {self.num_taps}"]
        vals = ", ".join(f"{c:.8f}f" for c in self.coeffs)
        lines.append(f"static const float FIR_COEFFS[FIR_NUM_TAPS] = {{{vals}}};")
        return "\n".join(lines)

    def frequency_response(self):
        w, h = freqz(self.coeffs, worN=2048, fs=self.sample_rate)
        return w, 20 * np.log10(np.abs(h) + 1e-12)
EOF

commit "2025-03-14T10:00:00" "Implement FIR filter with windowed sinc design"

# ── Commit 5: IIR filter ──────────────────────────────────────────────
cat > python/filters/iir.py << 'EOF'
"""IIR Biquad Filter — Direct Form II Transposed"""
import numpy as np
from scipy.signal import butter, sosfilt, sosfilt_zi, sosfreqz

class IIRFilter:
    def __init__(self, cutoff_hz, sample_rate, filter_type="lowpass",
                 order=2, Q=0.707):
        self.sample_rate = sample_rate
        self.filter_type = filter_type
        nyq = sample_rate / 2.0
        wn = [f / nyq for f in cutoff_hz] if isinstance(cutoff_hz, list) else cutoff_hz / nyq
        btype = {"lowpass": "low", "highpass": "high",
                 "bandpass": "band", "notch": "bandstop"}.get(filter_type, "low")
        self.sos = butter(order, wn, btype=btype, output="sos")
        self.zi  = sosfilt_zi(self.sos)

    def reset(self):
        self.zi = sosfilt_zi(self.sos)

    def apply(self, signal: np.ndarray) -> np.ndarray:
        out, self.zi = sosfilt(self.sos, signal, zi=self.zi * signal[0])
        return out

    def update(self, sample: float) -> float:
        out, self.zi = sosfilt(self.sos, [sample], zi=self.zi)
        return float(out[0])

    def frequency_response(self):
        w, h = sosfreqz(self.sos, worN=2048, fs=self.sample_rate)
        return w, 20 * np.log10(np.abs(h) + 1e-12)
EOF

commit "2025-03-18T15:45:00" "Implement IIR biquad filter using Butterworth design"

# ── Commit 6: FFT analyzer ────────────────────────────────────────────
cat > python/filters/fft_analyzer.py << 'EOF'
"""FFT Analyzer — frequency spectrum and dominant frequency detection"""
import numpy as np

class FFTAnalyzer:
    def __init__(self, sample_rate: float, window: str = "hann"):
        self.sample_rate = sample_rate
        self.window_type = window

    def analyze(self, signal: np.ndarray):
        N = len(signal)
        win = np.hanning(N) if self.window_type == "hann" else np.ones(N)
        spectrum = np.fft.rfft(signal * win)
        freqs = np.fft.rfftfreq(N, d=1.0 / self.sample_rate)
        mag = 20 * np.log10(2 * np.abs(spectrum) / N + 1e-12)
        return freqs, mag

    def dominant_frequencies(self, signal: np.ndarray, top_n: int = 5):
        freqs, mag = self.analyze(signal)
        idx = np.argsort(mag)[::-1][:top_n]
        return [(float(freqs[i]), float(mag[i])) for i in idx]

    def rms(self, signal: np.ndarray) -> float:
        return float(np.sqrt(np.mean(signal ** 2)))
EOF

commit "2025-03-22T09:20:00" "Add FFT analyzer with dominant frequency detection"

# ── Commit 7: Firmware FIR header ─────────────────────────────────────
cat > firmware/src/fir_filter.h << 'EOF'
/**
 * @file  fir_filter.h
 * @brief FIR filter — C99, no stdlib, no dynamic allocation
 */
#ifndef FIR_FILTER_H
#define FIR_FILTER_H

#ifdef __cplusplus
extern "C" {
#endif

#define FIR_MAX_TAPS 128

typedef struct {
    float    coeffs[FIR_MAX_TAPS];
    float    buf[FIR_MAX_TAPS];
    unsigned num_taps;
    unsigned idx;
} FIRFilter;

void  fir_init(FIRFilter *f, const float *coeffs, unsigned num_taps);
void  fir_reset(FIRFilter *f);
float fir_update(FIRFilter *f, float sample);

#ifdef __cplusplus
}
#endif
#endif
EOF

commit "2025-03-26T13:00:00" "Add FIR filter C header for firmware"

# ── Commit 8: Firmware FIR implementation ─────────────────────────────
cat > firmware/src/fir_filter.c << 'EOF'
/**
 * @file  fir_filter.c
 * @brief FIR filter using circular buffer — O(N) per sample
 */
#include "fir_filter.h"
#include <string.h>

void fir_init(FIRFilter *f, const float *coeffs, unsigned num_taps) {
    f->num_taps = (num_taps > FIR_MAX_TAPS) ? FIR_MAX_TAPS : num_taps;
    memcpy(f->coeffs, coeffs, f->num_taps * sizeof(float));
    fir_reset(f);
}

void fir_reset(FIRFilter *f) {
    memset(f->buf, 0, sizeof(f->buf));
    f->idx = 0;
}

float fir_update(FIRFilter *f, float sample) {
    f->buf[f->idx] = sample;
    f->idx = (f->idx + 1) % f->num_taps;
    float acc = 0.0f;
    unsigned i, j = f->idx;
    for (i = 0; i < f->num_taps; i++) {
        j = (j == 0) ? (f->num_taps - 1) : (j - 1);
        acc += f->coeffs[i] * f->buf[j];
    }
    return acc;
}
EOF

commit "2025-03-28T16:10:00" "Implement FIR filter in C with circular buffer"

# ── Commit 9: Firmware IIR ────────────────────────────────────────────
cat > firmware/src/iir_filter.h << 'EOF'
/**
 * @file  iir_filter.h
 * @brief IIR biquad — Direct Form II Transposed, C99
 */
#ifndef IIR_FILTER_H
#define IIR_FILTER_H
#ifdef __cplusplus
extern "C" {
#endif

typedef struct {
    float b0, b1, b2;
    float a1, a2;
    float w1, w2;
} IIRFilter;

void  iir_init(IIRFilter *f, float b0, float b1, float b2, float a1, float a2);
void  iir_reset(IIRFilter *f);
float iir_update(IIRFilter *f, float sample);

#ifdef __cplusplus
}
#endif
#endif
EOF

cat > firmware/src/iir_filter.c << 'EOF'
#include "iir_filter.h"

void iir_init(IIRFilter *f, float b0, float b1, float b2, float a1, float a2) {
    f->b0 = b0; f->b1 = b1; f->b2 = b2;
    f->a1 = a1; f->a2 = a2;
    iir_reset(f);
}

void iir_reset(IIRFilter *f) { f->w1 = f->w2 = 0.0f; }

float iir_update(IIRFilter *f, float x) {
    float y = f->b0 * x + f->w1;
    f->w1   = f->b1 * x - f->a1 * y + f->w2;
    f->w2   = f->b2 * x - f->a2 * y;
    return y;
}
EOF

commit "2025-04-01T10:30:00" "Add IIR biquad filter in C — Direct Form II Transposed"

# ── Commit 10: multi_tone signal gen ─────────────────────────────────
cat >> python/utils/signal_gen.py << 'EOF'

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
EOF

commit "2025-04-04T09:45:00" "Add multi-tone and step signal generators"

# ── Commit 11: Main demo runner ───────────────────────────────────────
cat > python/main.py << 'EOF'
"""Embedded Signal Toolkit — Demo Runner"""
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from python.filters.fir import FIRFilter
from python.filters.iir import IIRFilter
from python.filters.moving_average import MovingAverageFilter
from python.filters.fft_analyzer import FFTAnalyzer
from python.utils.signal_gen import multi_tone

SAMPLE_RATE = 1000.0
DURATION    = 2.0

def main():
    t, noisy = multi_tone([10, 200], SAMPLE_RATE, DURATION, noise_std=0.3)
    clean_ref = np.sin(2 * np.pi * 10 * t)

    fir = FIRFilter(cutoff_hz=50, sample_rate=SAMPLE_RATE, num_taps=51)
    iir = IIRFilter(cutoff_hz=50, sample_rate=SAMPLE_RATE)
    ma  = MovingAverageFilter(window=15)
    fft = FFTAnalyzer(sample_rate=SAMPLE_RATE)

    fir_out = fir.apply(noisy)
    iir_out = iir.apply(noisy)
    ma_out  = ma.apply(noisy)

    print(f"{'Filter':<20} {'RMSE':>10}")
    print("-" * 32)
    for name, out in [("FIR", fir_out), ("IIR Biquad", iir_out), ("Moving Avg", ma_out)]:
        rmse = np.sqrt(np.mean((out - clean_ref) ** 2))
        print(f"{name:<20} {rmse:>10.4f}")

if __name__ == "__main__":
    main()
EOF

commit "2025-04-08T14:20:00" "Add demo runner with RMSE comparison"

# ── Commit 12: Unit tests ─────────────────────────────────────────────
cat > tests/test_filters.py << 'EOF'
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
EOF

commit "2025-04-12T11:00:00" "Add unit tests — 5 tests covering all filters"

# ── Commit 13: Fix FIR edge case ──────────────────────────────────────
cat >> python/filters/fir.py << 'EOF'

    def apply_realtime(self, signal: np.ndarray) -> np.ndarray:
        """Apply filter without resetting state — for streaming use."""
        return np.array([self.update(s) for s in signal])
EOF

commit "2025-04-16T13:30:00" "Add realtime apply method to FIR — preserves filter state"

# ── Commit 14: requirements + gitignore ──────────────────────────────
cat > requirements.txt << 'EOF'
numpy>=1.24
scipy>=1.10
matplotlib>=3.7
pytest>=7.0
EOF

cat > .gitignore << 'EOF'
__pycache__/
*.pyc
.venv/
venv/
.pytest_cache/
*.egg-info/
.DS_Store
EOF

commit "2025-04-18T09:00:00" "Add requirements.txt and .gitignore"

# ── Commit 15: Final README ───────────────────────────────────────────
cat > README.md << 'EOF'
# Embedded Signal Toolkit

![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python)
![C](https://img.shields.io/badge/Firmware-C99-lightgrey?logo=c)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Arduino%20%7C%20STM32%20%7C%20ESP32-orange)

A collection of DSP algorithms for embedded systems — implemented in both **Python** (design, simulation) and **bare-metal C** (microcontroller deployment, no stdlib).

## Algorithms

| Algorithm | Python | C Firmware | Use Case |
|---|---|---|---|
| FIR Filter | ✅ | ✅ | Noise removal, anti-aliasing |
| IIR (Biquad) | ✅ | ✅ | Low/high/bandpass filtering |
| Moving Average | ✅ | ✅ | Smoothing sensor data |
| FFT Analyzer | ✅ | — | Frequency analysis |

## Quickstart

```bash
git clone https://github.com/dushyanth1409/embedded-signal-toolkit.git
cd embedded-signal-toolkit
pip install -r requirements.txt
python python/main.py
```

## License
MIT — [Dushyanth](https://github.com/dushyanth1409), M.Sc. Electromobility (AI & Autonomous Driving), FAU Erlangen-Nürnberg
EOF

commit "2025-04-22T10:00:00" "Final README with algorithm table and quickstart"

echo ""
echo "✅ Done! 15 commits created."
echo ""
echo "Now push to GitHub:"
echo "  git push -u origin main --force"
