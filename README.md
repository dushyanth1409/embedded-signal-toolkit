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
