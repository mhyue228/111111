# IOT401TC CW2: Smart Parking Optimization Simulation

## Overview
Simulation of four optimization strategies for the CW1 smart parking IoT system:
1. **Occupancy Prediction** — SMA / ARIMA / LSTM / GRU time-series forecasting
2. **Adaptive Energy Scheduling** — duty-cycle management based on occupancy
3. **Dynamic Pricing** — demand-driven tiered pricing
4. **Security Hardening** — STRIDE threat analysis with mTLS

## Environment
- Python 3.9+
- Windows (tested); Linux/macOS may require path adjustments

## Quick Start

```bash
# Step 1: Generate synthetic dataset (if not already present)
python data/generate_synthetic.py

# Step 2: Run full simulation
pip install -r requirements.txt
python run.py
```

## Output
- `output/figures/` — 8 IEEE-quality figures (PDF + PNG)
- `output/results/` — 4 CSV numerical results files

## Submission Package (ZIP)
The project is structured for direct CW2 submission:
- `/Manuscript Source` — `CW2_Paper_EN.tex` (LaTeX) or `CW2_Paper_CN.md` (Markdown)
- `/Simulation Environment` — `src/*.py`, `run.py`, `requirements.txt`
- `/Results Data` — `output/figures/*.pdf`, `output/results/*.csv`, `data/synthetic_lot_occupancy.csv`

## Reproducibility
- Random seed: `42` (numpy, random, tensorflow)
- TF deterministic mode: oneDNN disabled, single-thread
- Exact software versions listed in `requirements.txt`

## Author
Xingdi Huang (2575128)
IOT401TC: IoT for Smart Cities — CW2
