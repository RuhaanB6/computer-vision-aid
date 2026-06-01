# page-reader

A structure-aware reading assistant for blind and low-vision users that segments printed page photos into regions, recovers reading order, and provides directional capture guidance.

## Setup

```bash
conda env create -f environment.yml
conda activate layout
```

## Project layout

| Folder / File | Purpose |
|---|---|
| `pagereader/` | Main Python package — all importable source code lives here |
| `scripts/` | One-off runnable scripts (inference, evaluation, data prep) |
| `data/samples/` | Test images for manual inspection; not committed to git |
| `outputs/` | Model outputs, visualizations, logs; not committed to git |
| `notebooks/` | Exploratory Jupyter notebooks |
| `environment.yml` | Reproducible conda environment definition |
