"""
VR Head Movement Simulation for Burn Image
============================================
Simulates the effect of VR head movement over extended usage periods
on a burn-in test image. The head movement is modeled as a 2D random
walk (Ornstein-Uhlenbeck process with center-returning tendency),
and the result is computed efficiently via 2D convolution with the
position probability distribution kernel.

Author: Byung Geun Jun
Team: MR Display Hardware Team
"""

import os
import sys
import time
import numpy as np
from PIL import Image
from scipy import signal


def generate_head_movement_kernel(
    hours: float = 50.0,
    refresh_rate: int = 90,
    max_shift: int = 50,
    center_pull: float = 0.002,
    movement_scale: float = 1.0,
    seed: int = 42,
) -> np.ndarray:
    """
    Generate a 2D probability distribution kernel representing
    VR head movement positions over the specified duration.

    The head movement is modeled as an Ornstein-Uhlenbeck process:
    - Random walk with small per-frame pixel shifts
    - Weak center-returning force (users tend to look forward)
    - Bounded by max_shift in each direction

    Parameters
    ----------
    hours : float
        Total VR usage hours to simulate.
    refresh_rate : int
        VR display refresh rate in Hz (frames per second).
    max_shift : int
        Maximum pixel shift from center in any direction.
    center_pull : float
        Strength of center-returning tendency (0 = pure random walk,
        higher = more centered). Typical VR: 0.001 ~ 0.005.
    movement_scale : float
        Scale factor for per-frame movement magnitude.
    seed : int
        Random seed for reproducibility.

    Returns
    -------
    kernel : np.ndarray
        2D probability distribution kernel of shape
        (2*max_shift+1, 2*max_shift+1), normalized to sum to 1.
    """
    np.random.seed(seed)

    total_frames = int(hours * 3600 * refresh_rate)
    print(f"  Simulating {hours} hours × {refresh_rate}Hz = {total_frames:,} frames")

    kernel_size = 2 * max_shift + 1
    position_hist = np.zeros((kernel_size, kernel_size), dtype=np.float64)

    # Process in chunks to manage memory
    chunk_size = 5_000_000
    n_chunks = (total_frames + chunk_size - 1) // chunk_size

    # Ornstein-Uhlenbeck is an AR(1) process:
    #   x[n] = (1 - center_pull) * x[n-1] + dx[n]
    # Vectorize using scipy.signal.lfilter:
    #   b = [1], a = [1, -(1 - center_pull)]
    decay = 1.0 - center_pull
    b_coeff = np.array([1.0])
    a_coeff = np.array([1.0, -decay])

    y_carry = 0.0
    x_carry = 0.0

    for chunk_idx in range(n_chunks):
        start = chunk_idx * chunk_size
        end = min(start + chunk_size, total_frames)
        n = end - start

        # Random increments (Gaussian for natural head movement)
        dy = np.random.randn(n) * movement_scale
        dx = np.random.randn(n) * movement_scale

        # Vectorized AR(1) filter with carry-over state
        y_positions, y_state = signal.lfilter(
            b_coeff, a_coeff, dy, zi=np.array([y_carry * decay])
        )
        x_positions, x_state = signal.lfilter(
            b_coeff, a_coeff, dx, zi=np.array([x_carry * decay])
        )

        # Clip to max_shift bounds
        y_positions = np.clip(y_positions, -max_shift, max_shift)
        x_positions = np.clip(x_positions, -max_shift, max_shift)

        # Carry over last position for next chunk
        y_carry = y_positions[-1]
        x_carry = x_positions[-1]

        # Convert to integer indices for histogram
        y_indices = np.round(y_positions).astype(np.int32) + max_shift
        x_indices = np.round(x_positions).astype(np.int32) + max_shift

        y_indices = np.clip(y_indices, 0, kernel_size - 1)
        x_indices = np.clip(x_indices, 0, kernel_size - 1)

        # Accumulate into 2D histogram
        np.add.at(position_hist, (y_indices, x_indices), 1)

        progress = (chunk_idx + 1) / n_chunks * 100
        print(f"    Chunk {chunk_idx + 1}/{n_chunks} done ({progress:.0f}%)")

    # Normalize to probability distribution
    kernel = position_hist / position_hist.sum()

    # Print statistics
    y_center = max_shift
    x_center = max_shift
    y_coords, x_coords = np.meshgrid(
        np.arange(kernel_size) - max_shift,
        np.arange(kernel_size) - max_shift,
        indexing='ij'
    )
    mean_y = np.sum(y_coords * kernel)
    mean_x = np.sum(x_coords * kernel)
    std_y = np.sqrt(np.sum((y_coords - mean_y) ** 2 * kernel))
    std_x = np.sqrt(np.sum((x_coords - mean_x) ** 2 * kernel))

    print(f"  Kernel size: {kernel_size} × {kernel_size}")
    print(f"  Position mean: (y={mean_y:.2f}, x={mean_x:.2f})")
    print(f"  Position std:  (y={std_y:.2f}, x={std_x:.2f})")
    print(f"  Center weight: {kernel[y_center, x_center]:.6f}")
    print(f"  Max weight:    {kernel.max():.6f}")

    return kernel


def apply_head_movement(
    img_array: np.ndarray,
    kernel: np.ndarray,
) -> np.ndarray:
    """
    Apply VR head movement effect to an image using 2D convolution
    with the head movement probability distribution kernel.

    Uses mirror (reflect) padding before convolution to prevent
    dark edges caused by zero-padding at image boundaries.

    This is mathematically equivalent to:
    - For each frame, shift the image by the head position
    - Average all shifted images

    Parameters
    ----------
    img_array : np.ndarray
        Input image array (H, W) or (H, W, C).
    kernel : np.ndarray
        2D probability distribution kernel from generate_head_movement_kernel().

    Returns
    -------
    result : np.ndarray
        Output image with head movement effect applied (uint8).
    """
    img_float = img_array.astype(np.float64)

    # Pad size = kernel radius to fully eliminate edge artifacts
    pad_y = kernel.shape[0] // 2
    pad_x = kernel.shape[1] // 2

    if len(img_float.shape) == 3:
        # Mirror-pad the image (reflect mode) per channel
        padded = np.pad(
            img_float,
            ((pad_y, pad_y), (pad_x, pad_x), (0, 0)),
            mode='reflect'
        )
        conv = np.zeros_like(padded)
        for c in range(padded.shape[2]):
            conv[:, :, c] = signal.fftconvolve(
                padded[:, :, c], kernel, mode='same'
            )
        # Crop back to original size
        result = conv[pad_y:-pad_y, pad_x:-pad_x, :]
    else:
        padded = np.pad(
            img_float,
            ((pad_y, pad_y), (pad_x, pad_x)),
            mode='reflect'
        )
        conv = signal.fftconvolve(padded, kernel, mode='same')
        result = conv[pad_y:-pad_y, pad_x:-pad_x]

    result = np.clip(result, 0, 255).astype(np.uint8)
    return result


def save_kernel_visualization(kernel: np.ndarray, output_path: str):
    """Save a visualization of the head movement kernel."""
    try:
        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt

        fig, axes = plt.subplots(1, 2, figsize=(14, 6))

        max_shift = kernel.shape[0] // 2

        # 2D heatmap
        im = axes[0].imshow(
            kernel, cmap='hot', interpolation='nearest',
            extent=[-max_shift, max_shift, max_shift, -max_shift]
        )
        axes[0].set_title('Head Movement Position Distribution', fontsize=14)
        axes[0].set_xlabel('X Shift (pixels)')
        axes[0].set_ylabel('Y Shift (pixels)')
        plt.colorbar(im, ax=axes[0], label='Probability')

        # Cross-section through center
        center = max_shift
        axes[1].plot(
            np.arange(kernel.shape[1]) - max_shift,
            kernel[center, :], 'b-', label='Horizontal', linewidth=1.5
        )
        axes[1].plot(
            np.arange(kernel.shape[0]) - max_shift,
            kernel[:, center], 'r-', label='Vertical', linewidth=1.5
        )
        axes[1].set_title('Cross-Section through Center', fontsize=14)
        axes[1].set_xlabel('Shift (pixels)')
        axes[1].set_ylabel('Probability')
        axes[1].legend()
        axes[1].grid(True, alpha=0.3)

        plt.tight_layout()
        plt.savefig(output_path, dpi=150, bbox_inches='tight')
        plt.close()
        print(f"  Saved kernel visualization: {os.path.basename(output_path)}")
    except ImportError:
        print("  Skipped kernel visualization (matplotlib not installed)")


def simulate_vr_head_movement(
    input_path: str,
    output_dir: str,
    hours: float = 50.0,
    refresh_rate: int = 90,
    max_shift: int = 50,
    center_pull: float = 0.002,
    movement_scale: float = 1.0,
    seed: int = 42,
) -> str:
    """
    Full pipeline: simulate VR head movement and apply to image.

    Parameters
    ----------
    input_path : str
        Path to input image.
    output_dir : str
        Directory for output files.
    hours : float
        VR usage hours to simulate.
    refresh_rate : int
        VR display refresh rate (Hz).
    max_shift : int
        Maximum pixel shift from center.
    center_pull : float
        Center-returning tendency strength.
    movement_scale : float
        Per-frame movement magnitude scale.
    seed : int
        Random seed.

    Returns
    -------
    output_path : str
        Path to the saved output image.
    """
    os.makedirs(output_dir, exist_ok=True)
    total_start = time.time()

    print("=" * 60)
    print(f"  VR Head Movement Simulation ({hours:.0f} hours)")
    print("=" * 60)

    # Load image
    print(f"\n[1/4] Loading image: {os.path.basename(input_path)}")
    img = Image.open(input_path)
    img_array = np.array(img)
    print(f"  Image shape: {img_array.shape}")
    print(f"  Pixel range: [{img_array.min()}, {img_array.max()}]")

    # Generate kernel
    print(f"\n[2/4] Generating head movement kernel...")
    print(f"  Parameters:")
    print(f"    Duration:       {hours} hours")
    print(f"    Refresh rate:   {refresh_rate} Hz")
    print(f"    Max shift:      ±{max_shift} pixels")
    print(f"    Center pull:    {center_pull}")
    print(f"    Movement scale: {movement_scale}")

    kernel = generate_head_movement_kernel(
        hours=hours,
        refresh_rate=refresh_rate,
        max_shift=max_shift,
        center_pull=center_pull,
        movement_scale=movement_scale,
        seed=seed,
    )

    # Save kernel visualization
    print(f"\n[3/4] Saving kernel visualization...")
    kernel_vis_path = os.path.join(
        output_dir,
        f"vr_head_movement_{hours:.0f}h_kernel.png"
    )
    save_kernel_visualization(kernel, kernel_vis_path)

    # Apply convolution
    print(f"\n[4/4] Applying head movement convolution...")
    conv_start = time.time()
    result_array = apply_head_movement(img_array, kernel)
    conv_time = time.time() - conv_start
    print(f"  Convolution time: {conv_time:.2f}s")
    print(f"  Result pixel range: [{result_array.min()}, {result_array.max()}]")

    # Save output
    basename = os.path.splitext(os.path.basename(input_path))[0]
    output_filename = f"{basename}_vr_head_movement_{hours:.0f}h.bmp"
    output_path = os.path.join(output_dir, output_filename)

    result_img = Image.fromarray(result_array)
    result_img.save(output_path)
    print(f"  Saved: {output_filename}")

    total_time = time.time() - total_start
    print(f"\n{'=' * 60}")
    print(f"  COMPLETED in {total_time:.2f} seconds")
    print(f"  Output: {output_path}")
    print(f"{'=' * 60}\n")

    return output_path


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_dir = os.path.join(base_dir, "output")

    input_path = os.path.join(
        output_dir, "Final_averaged_image_millions_shift_scaled_255.bmp"
    )

    if not os.path.exists(input_path):
        print(f"ERROR: Input file not found: {input_path}")
        sys.exit(1)

    simulate_vr_head_movement(
        input_path=input_path,
        output_dir=output_dir,
        hours=50.0,
        refresh_rate=90,
        max_shift=50,
        center_pull=0.002,
        movement_scale=1.0,
        seed=42,
    )
