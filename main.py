"""
Burn Image Creation Pipeline - Main Orchestrator
=================================================
This script runs all image processing pipelines sequentially.

Author: Byung Geun Jun
Team: MR Display Hardware Team
"""

import os
import sys
import time
import numpy as np
from PIL import Image
from datetime import datetime

# Add src directory to path
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
SRC_DIR = os.path.join(BASE_DIR, "src")
INPUT_DIR = os.path.join(BASE_DIR, "input")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")

sys.path.insert(0, SRC_DIR)


class PipelineOrchestrator:
    """Orchestrates all image processing pipelines."""

    def __init__(self, input_dir: str, output_dir: str):
        self.input_dir = input_dir
        self.output_dir = output_dir
        self.image_extensions = {'.bmp', '.png', '.jpg', '.jpeg', '.tiff', '.gif'}
        os.makedirs(output_dir, exist_ok=True)

    def log(self, message: str, level: str = "INFO"):
        """Print formatted log message."""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"[{timestamp}] [{level}] {message}")

    def get_image_files(self, directory: str) -> list:
        """Get list of image files in directory."""
        files = []
        for filename in sorted(os.listdir(directory)):
            ext = os.path.splitext(filename)[1].lower()
            if ext in self.image_extensions:
                files.append(filename)
        return files

    # =========================================================================
    # Pipeline 1: Mean Image Creation
    # =========================================================================
    def pipeline_mean_images(self):
        """Create uniform color images using mean pixel values."""
        self.log("=" * 60)
        self.log("Pipeline 1: Mean Image Creation")
        self.log("=" * 60)

        mean_output_dir = os.path.join(self.output_dir, "01_mean_images")
        os.makedirs(mean_output_dir, exist_ok=True)

        for filename in self.get_image_files(self.input_dir):
            input_path = os.path.join(self.input_dir, filename)
            output_path = os.path.join(mean_output_dir, filename)

            img = Image.open(input_path)
            img_array = np.array(img)

            if len(img_array.shape) == 3:
                mean_value = img_array.mean(axis=(0, 1)).astype(np.uint8)
                mean_image = np.full_like(img_array, mean_value)
            else:
                mean_value = int(img_array.mean())
                mean_image = np.full_like(img_array, mean_value)

            result = Image.fromarray(mean_image)
            result.save(output_path)
            self.log(f"  Created: {filename} (mean: {mean_value})")

        self.log("Pipeline 1 completed.\n")

    # =========================================================================
    # Pipeline 2: Normalize Images
    # =========================================================================
    def pipeline_normalize_images(self):
        """Normalize and scale images to 0-255 range."""
        self.log("=" * 60)
        self.log("Pipeline 2: Normalize Images (0-255 scaling)")
        self.log("=" * 60)

        norm_output_dir = os.path.join(self.output_dir, "02_normalized_images")
        os.makedirs(norm_output_dir, exist_ok=True)

        for filename in self.get_image_files(self.input_dir):
            input_path = os.path.join(self.input_dir, filename)
            output_path = os.path.join(norm_output_dir, filename)

            img = Image.open(input_path)
            img_array = np.array(img, dtype=np.float32)

            min_val = img_array.min()
            max_val = img_array.max()

            if max_val - min_val > 0:
                normalized = (img_array - min_val) / (max_val - min_val) * 255
            else:
                normalized = np.zeros_like(img_array)

            result = Image.fromarray(normalized.astype(np.uint8))
            result.save(output_path)
            self.log(f"  Normalized: {filename} [{min_val:.0f}, {max_val:.0f}] -> [0, 255]")

        self.log("Pipeline 2 completed.\n")

    # =========================================================================
    # Pipeline 3: Combined Averaged Image
    # =========================================================================
    def pipeline_averaged_image(self):
        """Create pixel-wise averaged image from all inputs."""
        self.log("=" * 60)
        self.log("Pipeline 3: Combined Averaged Image")
        self.log("=" * 60)

        images = []
        first_shape = None

        for filename in self.get_image_files(self.input_dir):
            input_path = os.path.join(self.input_dir, filename)
            img = Image.open(input_path)
            img_array = np.array(img, dtype=np.float32)

            if first_shape is None:
                first_shape = img_array.shape

            images.append(img_array)
            self.log(f"  Loaded: {filename}")

        if images:
            stacked = np.stack(images, axis=0)
            averaged = np.mean(stacked, axis=0).astype(np.uint8)

            output_path = os.path.join(self.output_dir, "averaged_image.bmp")
            result = Image.fromarray(averaged)
            result.save(output_path)
            self.log(f"  Stacked shape: {stacked.shape}")
            self.log(f"  Averaged shape: {averaged.shape}")
            self.log(f"  Saved: averaged_image.bmp")

        self.log("Pipeline 3 completed.\n")
        return os.path.join(self.output_dir, "averaged_image.bmp")

    # =========================================================================
    # Pipeline 4: Scale Averaged Image
    # =========================================================================
    def pipeline_scale_averaged_image(self, input_path: str):
        """Scale averaged image to 0-255 range."""
        self.log("=" * 60)
        self.log("Pipeline 4: Scale Averaged Image")
        self.log("=" * 60)

        img = Image.open(input_path)
        img_array = np.array(img, dtype=np.float32)

        min_val = img_array.min()
        max_val = img_array.max()

        self.log(f"  Original range: [{min_val:.1f}, {max_val:.1f}]")

        if max_val - min_val > 0:
            scaled = (img_array - min_val) / (max_val - min_val) * 255
        else:
            scaled = np.zeros_like(img_array)

        output_path = os.path.join(self.output_dir, "averaged_image_scaled.bmp")
        result = Image.fromarray(scaled.astype(np.uint8))
        result.save(output_path)

        self.log(f"  Scaled range: [0, 255]")
        self.log(f"  Saved: averaged_image_scaled.bmp")
        self.log("Pipeline 4 completed.\n")

        return output_path

    # =========================================================================
    # Pipeline 5: Random Pixel Shift (with blending)
    # =========================================================================
    def pipeline_random_shift_blend(self, input_path: str, iterations: int = 10000, max_shift: int = 50):
        """Apply random pixel shifts with edge blending."""
        self.log("=" * 60)
        self.log(f"Pipeline 5: Random Pixel Shift (Blending, {iterations} iterations)")
        self.log("=" * 60)

        img = Image.open(input_path)
        img_array = np.array(img)

        # Simulate random walk
        shift_choices = np.random.choice(4, size=iterations)
        y_shift, x_shift = 0, 0

        for choice in shift_choices:
            if choice == 0 and y_shift > -max_shift:
                y_shift -= 1
            elif choice == 1 and y_shift < max_shift:
                y_shift += 1
            elif choice == 2 and x_shift > -max_shift:
                x_shift -= 1
            elif choice == 3 and x_shift < max_shift:
                x_shift += 1

        # Apply shift with roll
        result = img_array.copy()
        if y_shift != 0:
            result = np.roll(result, y_shift, axis=0)
        if x_shift != 0:
            result = np.roll(result, x_shift, axis=1)

        # Blend edges
        result = self._blend_edges(result, y_shift, x_shift)

        output_path = os.path.join(self.output_dir, "averaged_image_scaled_shifted_blend.bmp")
        Image.fromarray(result).save(output_path)

        self.log(f"  Final shift: (y={y_shift}, x={x_shift})")
        self.log(f"  Saved: averaged_image_scaled_shifted_blend.bmp")
        self.log("Pipeline 5 completed.\n")

        return output_path

    def _blend_edges(self, img_array: np.ndarray, y_shift: int, x_shift: int, blend_width: int = 30) -> np.ndarray:
        """Blend wrapped edges for smooth transitions."""
        result = img_array.copy().astype(np.float32)
        height, width = result.shape[:2]

        if y_shift > 0:
            for i in range(min(blend_width, y_shift)):
                alpha = i / blend_width
                result[i] = result[i] * alpha + result[y_shift + i] * (1 - alpha)
        elif y_shift < 0:
            y_abs = abs(y_shift)
            for i in range(min(blend_width, y_abs)):
                alpha = i / blend_width
                idx = height - 1 - i
                result[idx] = result[idx] * alpha + result[height - y_abs - 1 - i] * (1 - alpha)

        if x_shift > 0:
            for i in range(min(blend_width, x_shift)):
                alpha = i / blend_width
                result[:, i] = result[:, i] * alpha + result[:, x_shift + i] * (1 - alpha)
        elif x_shift < 0:
            x_abs = abs(x_shift)
            for i in range(min(blend_width, x_abs)):
                alpha = i / blend_width
                idx = width - 1 - i
                result[:, idx] = result[:, idx] * alpha + result[:, width - x_abs - 1 - i] * (1 - alpha)

        return result.astype(np.uint8)

    # =========================================================================
    # Pipeline 6: Random Pixel Shift (with mirror padding)
    # =========================================================================
    def pipeline_random_shift_mirror(self, input_path: str, iterations: int = 10000, max_shift: int = 50):
        """Apply random pixel shifts with mirror padding."""
        self.log("=" * 60)
        self.log(f"Pipeline 6: Random Pixel Shift (Mirror, {iterations} iterations)")
        self.log("=" * 60)

        img = Image.open(input_path)
        img_array = np.array(img)

        # Simulate random walk
        shift_choices = np.random.choice(4, size=iterations)
        y_shift, x_shift = 0, 0

        for choice in shift_choices:
            if choice == 0 and y_shift > -max_shift:
                y_shift -= 1
            elif choice == 1 and y_shift < max_shift:
                y_shift += 1
            elif choice == 2 and x_shift > -max_shift:
                x_shift -= 1
            elif choice == 3 and x_shift < max_shift:
                x_shift += 1

        # Apply mirror padding and shift
        result = self._apply_mirror_shift(img_array, y_shift, x_shift)

        output_path = os.path.join(self.output_dir, "averaged_image_scaled_shifted_mirror.bmp")
        Image.fromarray(result).save(output_path)

        self.log(f"  Final shift: (y={y_shift}, x={x_shift})")
        self.log(f"  Saved: averaged_image_scaled_shifted_mirror.bmp")
        self.log("Pipeline 6 completed.\n")

        return output_path

    def _apply_mirror_shift(self, img_array: np.ndarray, y_shift: int, x_shift: int) -> np.ndarray:
        """Apply shift with mirror padding."""
        abs_y = abs(y_shift)
        abs_x = abs(x_shift)

        if abs_y > 0 or abs_x > 0:
            padded = np.pad(img_array, ((abs_y, abs_y), (abs_x, abs_x), (0, 0)), mode='reflect')
            height, width = img_array.shape[:2]
            start_y = abs_y - y_shift
            start_x = abs_x - x_shift
            result = padded[start_y:start_y + height, start_x:start_x + width]
        else:
            result = img_array.copy()

        return result

    # =========================================================================
    # Pipeline 7: Million-Scale Random Shift
    # =========================================================================
    def pipeline_millions_shift(self, input_path: str, iterations: int = 5000000, max_shift: int = 50):
        """Apply millions of random pixel shifts with mirror padding."""
        self.log("=" * 60)
        self.log(f"Pipeline 7: Million-Scale Random Shift ({iterations:,} iterations)")
        self.log("=" * 60)

        img = Image.open(input_path)
        img_array = np.array(img)

        self.log(f"  Simulating {iterations:,} random shifts...")

        # Vectorized random walk
        shift_choices = np.random.choice(4, size=iterations)

        y_moves = np.zeros(iterations, dtype=np.int32)
        x_moves = np.zeros(iterations, dtype=np.int32)

        y_moves[shift_choices == 0] = -1
        y_moves[shift_choices == 1] = 1
        x_moves[shift_choices == 2] = -1
        x_moves[shift_choices == 3] = 1

        y_cumsum = np.clip(np.cumsum(y_moves), -max_shift, max_shift)
        x_cumsum = np.clip(np.cumsum(x_moves), -max_shift, max_shift)

        y_shift = int(y_cumsum[-1])
        x_shift = int(x_cumsum[-1])

        # Apply mirror shift
        result = self._apply_mirror_shift(img_array, y_shift, x_shift)

        output_path = os.path.join(self.output_dir, "averaged_image_millions_shift.bmp")
        Image.fromarray(result).save(output_path)

        self.log(f"  Final shift: (y={y_shift}, x={x_shift})")
        self.log(f"  Saved: averaged_image_millions_shift.bmp")
        self.log("Pipeline 7 completed.\n")

        return output_path

    # =========================================================================
    # Pipeline 8: Create PowerPoint Presentation
    # =========================================================================
    def pipeline_create_ppt(self):
        """Create PowerPoint presentation documenting the pipeline."""
        self.log("=" * 60)
        self.log("Pipeline 8: Create PowerPoint Presentation")
        self.log("=" * 60)

        try:
            from importlib import import_module
            create_ppt = import_module("08_create_ppt")
            create_presentation = create_ppt.create_presentation
            prs = create_presentation()
            output_path = os.path.join(self.output_dir, "Burn_Image_Creation_Pipeline.pptx")
            prs.save(output_path)
            self.log(f"  Saved: Burn_Image_Creation_Pipeline.pptx")
        except ImportError:
            self.log("  Skipped: python-pptx not installed", level="WARN")
        except Exception as e:
            self.log(f"  Error: {str(e)}", level="ERROR")

        self.log("Pipeline 8 completed.\n")

    # =========================================================================
    # Run All Pipelines
    # =========================================================================
    def run_all(self):
        """Run all pipelines sequentially."""
        start_time = time.time()

        print("\n" + "=" * 60)
        print("  BURN IMAGE CREATION PIPELINE")
        print("  " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        print("=" * 60 + "\n")

        self.log(f"Input directory: {self.input_dir}")
        self.log(f"Output directory: {self.output_dir}")
        self.log(f"Found {len(self.get_image_files(self.input_dir))} images\n")

        # Pipeline 1: Mean images
        self.pipeline_mean_images()

        # Pipeline 2: Normalize images
        self.pipeline_normalize_images()

        # Pipeline 3: Combined averaged image
        averaged_path = self.pipeline_averaged_image()

        # Pipeline 4: Scale averaged image
        scaled_path = self.pipeline_scale_averaged_image(averaged_path)

        # Pipeline 5: Random shift with blending
        self.pipeline_random_shift_blend(scaled_path)

        # Pipeline 6: Random shift with mirror
        self.pipeline_random_shift_mirror(scaled_path)

        # Pipeline 7: Millions of shifts
        self.pipeline_millions_shift(scaled_path)

        # Pipeline 8: Create PPT
        self.pipeline_create_ppt()

        # Summary
        elapsed = time.time() - start_time
        print("=" * 60)
        print("  ALL PIPELINES COMPLETED")
        print(f"  Total time: {elapsed:.2f} seconds")
        print("=" * 60 + "\n")

        # List output files
        self.log("Output files:")
        for root, dirs, files in os.walk(self.output_dir):
            level = root.replace(self.output_dir, '').count(os.sep)
            indent = '  ' * level
            folder = os.path.basename(root)
            if level == 0:
                for f in sorted(files):
                    self.log(f"  {f}")
            else:
                self.log(f"  {indent}{folder}/")
                for f in sorted(files):
                    self.log(f"  {indent}  {f}")


def main():
    """Main entry point."""
    orchestrator = PipelineOrchestrator(INPUT_DIR, OUTPUT_DIR)
    orchestrator.run_all()


if __name__ == "__main__":
    main()
