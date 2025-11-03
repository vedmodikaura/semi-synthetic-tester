# Network A/B Testing: Replication Package

Complete replication materials for bachelor's dissertation on bias in clustered network experiments.

## Quick Start
```bash
# Clone/download this repository
# Then run:
bash run_all.sh
```

This executes the full pipeline:
1. Download real Facebook & email networks
2. Extract 10 ego-networks
3. Run 4,500 simulations (10 networks × 3 methods × 3 γ × 50 reps)
4. Generate analysis and figures

**Runtime:** ~5-7 minutes on standard hardware

## Output Files

- `results/simulation_results.csv` - Full simulation data
- `figures/validation_scatter.png` - Formula validation (R² > 0.90)
- `figures/mse_comparison.png` - Bias-variance tradeoff

## Requirements

- Python 3.7+
- See `requirements.txt` for packages

## Manual Execution

Run scripts individually:
```bash
pip install -r requirements.txt
python 01_download_data.py
python 02_extract_networks.py
python 03_run_simulations.py
python 04_analyze_results.py
```

## Key Findings

1. Bias formula validated: empirical bias = γs̄ (R² = 0.91)
2. Dense networks show catastrophic bias (up to 2000% overestimation)
3. Individual randomization optimal when γ > 0.15

## Data Sources

- Facebook ego-networks: Stanford SNAP
- Email networks: Stanford SNAP

All data downloaded automatically from public sources.
