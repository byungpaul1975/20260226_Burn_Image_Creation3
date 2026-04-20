import os
import numpy as np
from PIL import Image

def random_pixel_shift_millions(img_array: np.ndarray, iterations: int = 5000000, max_shift: int = 50) -> tuple:
    """
    Apply millions of random 1-pixel shifts with mirror padding.
    Optimized using vectorized random walk simulation.
    """
    print(f"Simulating {iterations:,} random shifts...")

    shift_choices = np.random.choice(4, size=iterations)

    y_moves = np.zeros(iterations, dtype=np.int32)
    x_moves = np.zeros(iterations, dtype=np.int32)

    y_moves[shift_choices == 0] = -1  # up
    y_moves[shift_choices == 1] = 1   # down
    x_moves[shift_choices == 2] = -1  # left
    x_moves[shift_choices == 3] = 1   # right

    y_cumsum = np.cumsum(y_moves)
    x_cumsum = np.cumsum(x_moves)

    y_cumsum = np.clip(y_cumsum, -max_shift, max_shift)
    x_cumsum = np.clip(x_cumsum, -max_shift, max_shift)

    current_y_shift = int(y_cumsum[-1])
    current_x_shift = int(x_cumsum[-1])

    print(f"Final shift after {iterations:,} iterations: (y={current_y_shift}, x={current_x_shift})")

    abs_y = abs(current_y_shift)
    abs_x = abs(current_x_shift)

    if abs_y > 0 or abs_x > 0:
        padded = np.pad(img_array, ((abs_y, abs_y), (abs_x, abs_x), (0, 0)), mode='reflect')
        height, width = img_array.shape[:2]
        start_y = abs_y - current_y_shift
        start_x = abs_x - current_x_shift
        result = padded[start_y:start_y + height, start_x:start_x + width]
    else:
        result = img_array.copy()

    return result, current_y_shift, current_x_shift

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_dir = os.path.join(base_dir, "output")

    input_path = os.path.join(output_dir, "averaged_image_scaled.bmp")
    output_path = os.path.join(output_dir, "averaged_image_millions_shift.bmp")

    print("Loading averaged_image_scaled.bmp...")
    img = Image.open(input_path)
    img_array = np.array(img)
    print(f"Image shape: {img_array.shape}\n")

    iterations = 5_000_000
    shifted_array, y_shift, x_shift = random_pixel_shift_millions(img_array, iterations=iterations, max_shift=50)

    result = Image.fromarray(shifted_array)
    result.save(output_path)

    print(f"\nSaved to: {output_path}")
