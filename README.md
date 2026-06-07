# page-reader

A structure-aware reading assistant for blind and low-vision users. Detects layout regions in a page photo, runs OCR on text-bearing regions, and presents an interactive inspector where clicking a region speaks it aloud.

## Setup

```bash
conda env create -f environment.yml
conda activate layout
```

First run downloads model weights (DocLayout-YOLO from HuggingFace, EasyOCR recognition models). Expect a few minutes on the first invocation; subsequent runs use the cache.

### Text-to-speech requirements

The interactive inspector uses platform-native TTS:

- **macOS** — Uses the built-in `say` command. No setup needed. *(Tested.)*
- **Linux** — Requires `espeak`. Install with `sudo apt install espeak` (Debian/Ubuntu) or your distro's equivalent. *(Untested.)*
- **Windows** — Uses PowerShell's built-in `System.Speech` (ships with Windows 10+). No setup needed. Text containing apostrophes or single quotes may render incorrectly due to PowerShell string escaping. *(Untested.)*

## Usage

### Interactive inspector (primary demo)

Opens a window with the page image, draws boxes around text-bearing regions, and reads a region aloud when clicked. Press `Escape` to stop speech mid-sentence. Closing the window stops any in-progress audio.

```bash
python display_func.py data/samples/academic.jpg
```

### Development scripts

Smoke tests for individual pipeline stages, useful when debugging one layer in isolation:

```bash
# Layout detection only — prints region JSON
python -m scripts.run_detect data/samples/academic.jpg

# Detection + saved annotated PNG in outputs/
python -m scripts.run_visualize data/samples/academic.jpg

# Detection + OCR — prints region JSON with text fields
python -m scripts.run_ocr data/samples/academic.jpg
```

Scripts must be run from the project root with the `layout` env active.

## Project layout

| Folder / File | Purpose |
|---|---|
| `pagereader/` | Main Python package — all importable source code lives here |
| `pagereader/detect.py` | Layout region detection wrapper (DocLayout-YOLO backend) |
| `pagereader/ocr.py` | OCR wrapper over text-bearing regions (EasyOCR backend) |
| `scripts/` | Per-stage smoke tests for inference layers |
| `display_func.py` | Interactive inspector — main demo entry point |
| `data/samples/` | Test images for manual inspection; not committed to git |
| `outputs/` | Annotated images and other generated artifacts; not committed to git |
| `notebooks/` | Exploratory Jupyter notebooks |
| `environment.yml` | Reproducible conda environment definition |

## Notes

- OCR currently runs English-only by default. To handle Hindi or other languages, edit the `languages` argument in `display_func.py` or `scripts/run_ocr.py` (e.g. `RegionOCR(languages=("hi", "en"))`).
- Apple Silicon: EasyOCR is pinned to CPU mode (`gpu=False`) due to MPS quirks. Detection runs on CPU as well. Both are fast enough for single-image inspection.