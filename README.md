# 20260226_Burn_Image_Creation3

Burn image creation pipeline for MR display burn-in testing. Generates realistic burn-in test patterns by combining multiple input images through averaging, scaling, random shifting, and VR head movement simulation.

## Overview

This pipeline processes VR display screenshots through multiple stages to create burn-in test images that simulate long-term pixel degradation patterns. The VR head movement simulation uses an Ornstein-Uhlenbeck process to model realistic user head motion, applied via efficient 2D FFT convolution.

## Pipeline Stages

| Stage | Description |
|-------|-------------|
| **1. Mean Image** | Creates uniform color images using per-channel mean pixel values |
| **2. Normalize** | Scales pixel intensity range to [0, 255] |
| **3. Averaged Image** | Pixel-wise averaging across all input images |
| **4. Scale** | Re-scales the averaged image to full [0, 255] range |
| **5. Random Shift (Blend)** | Random walk pixel shift with edge blending |
| **6. Random Shift (Mirror)** | Random walk pixel shift with mirror padding |
| **7. Million-Scale Shift** | Vectorized random walk with 5M+ iterations |
| **8. VR Head Movement** | Ornstein-Uhlenbeck head motion simulation (50h / 500h) |

## Project Structure

```
20260226_Burn_Image_Creation3/
├── main.py                  # Pipeline orchestrator (runs all stages)
├── requirements.txt         # Python dependencies
├── config/                  # Configuration files
├── src/                     # Individual pipeline modules
│   ├── 01_mean_image.py
│   ├── 02_normalize_image.py
│   ├── 03_averaged_image.py
│   ├── 04_scale_image.py
│   ├── 05_random_shift_image.py
│   ├── 06_shift_mirror_image.py
│   ├── 07_shift_millions.py
│   ├── 08_create_ppt.py
│   ├── 09_combined_mean_image.py
│   ├── 10_shift_averaged_image.py
│   └── 11_vr_head_movement.py
├── input/                   # Input BMP images (VR screenshots)
├── output/                  # Generated burn-in test images
├── data/                    # Intermediate data
├── docs/                    # Documentation and reports
├── tests/                   # Test files
├── show_histogram.py        # Histogram visualization utility
└── create_histogram_ppt.py  # Histogram analysis PPT generator
```

## Setup

```bash
pip install -r requirements.txt
```

### Dependencies

- **NumPy** - Array operations and vectorized computation
- **Pillow** - Image I/O (BMP, PNG)
- **SciPy** - FFT convolution and signal filtering
- **matplotlib** - Kernel visualization and histograms
- **python-pptx** - PowerPoint report generation

## Usage

Run the full pipeline:

```bash
python main.py
```

Run VR head movement simulation independently:

```bash
python src/11_vr_head_movement.py
```

## Key Algorithm: VR Head Movement Simulation

The VR head movement is modeled as an **Ornstein-Uhlenbeck process** (mean-reverting random walk):

```
x[n] = (1 - center_pull) × x[n-1] + dx[n]
```

- **center_pull** (0.002): Simulates tendency to look forward
- **movement_scale** (1.0): Per-frame movement magnitude
- **refresh_rate** (90 Hz): VR display refresh rate

The resulting position probability distribution is applied as a 2D convolution kernel using FFT for efficiency, with mirror padding to prevent edge artifacts.

## Author

**Byung Geun Jun** - MR Display Hardware Team
