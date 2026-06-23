# Embedded Signal Toolkit

![Python](https://img.shields.io/badge/Python-3.9+-blue?logo=python)
![C](https://img.shields.io/badge/Firmware-C99-lightgrey?logo=c)
![License](https://img.shields.io/badge/License-MIT-green)
![Platform](https://img.shields.io/badge/Platform-Arduino%20%7C%20STM32%20%7C%20ESP32-orange)

A collection of common DSP algorithms for embedded systems — implemented in both **Python** (design, simulation, visualization) and **bare-metal C** (microcontroller deployment, no stdlib).

## Algorithms

| Algorithm | Python | C Firmware | Use Case |
|---|---|---|---|
| FIR Filter | ✅ | ✅ | Noise removal, anti-aliasing |
| IIR (Biquad) | ✅ | ✅ | Low/high/bandpass filtering |
| Moving Average | ✅ | ✅ | Smoothing sensor data |
| FFT Analyzer | ✅ | ✅ | Frequency analysis |
| RMS Calculator | ✅ | ✅ | Power/vibration monitoring |
| Peak Detector | ✅ | ✅ | Event detection |

## Quickstart

```bash
git clone https://github.com/dushyanth1409/embedded-signal-toolkit.git
cd embedded-signal-toolkit
pip install -r requirements.txt
python python/main.py
```

## Python Usage

```python
from python.filters.fir import FIRFilter
from python.filters.iir import IIRFilter
from python.filters.moving_average import MovingAverageFilter

fir = FIRFilter(cutoff_hz=50, sample_rate=1000, num_taps=31)
filtered = fir.apply(signal)

iir = IIRFilter(cutoff_hz=50, sample_rate=1000, filter_type='lowpass')
filtered = iir.apply(signal)

ma = MovingAverageFilter(window=10)
filtered = ma.apply(signal)
```

## Firmware (C99)

No dynamic memory, no stdlib — suitable for bare-metal and RTOS environments.

```c
#include "fir_filter.h"
#include "iir_filter.h"

FIRFilter fir;
fir_init(&fir, coeffs, NUM_TAPS);
float out = fir_update(&fir, new_sample);

IIRFilter iir;
iir_init(&iir, b0, b1, b2, a1, a2);
float out = iir_update(&iir, new_sample);
```

## Repository Structure

```
embedded-signal-toolkit/
├── python/
│   ├── filters/
│   │   ├── fir.py
│   │   ├── iir.py
│   │   ├── moving_average.py
│   │   ├── fft_analyzer.py
│   │   └── peak_detector.py
│   ├── utils/signal_gen.py
│   └── main.py
├── firmware/src/
│   ├── fir_filter.c / .h
│   ├── iir_filter.c / .h
│   └── moving_avg.c / .h
├── tests/test_filters.py
├── requirements.txt
└── README.md
```

## License

MIT — [Dushyanth](https://github.com/dushyanth1409), M.Sc. Electromobility (AI & Autonomous Driving), FAU Erlangen-Nürnberg
