import os
import numpy as np
from PIL import Image

def random_pixel_shift_mirror(img_array: np.ndarray, iterations: int = 10000, max_shift: int = 50) -> tuple:
    """
    Apply random 1-pixel shifts with mirror padding for edges.
    """
    shift_choices = np.random.choice(4, size=iterations)

    current_y_shift = 0
    current_x_shift = 0

    for choice in shift_choices:
        if choice == 0 and current_y_shift > -max_shift:  # up
            current_y_shift -= 1
        elif choice == 1 and current_y_shift < max_shift:  # down
            current_y_shift += 1
        elif choice == 2 and current_x_shift > -max_shift:  # left
            current_x_shift -= 1
        elif choice == 3 and current_x_shift < max_shift:  # right
            current_x_shift += 1

    abs_y = abs(current_y_shift)
    abs_x = abs(current_x_shift)

    padded = np.pad(img_array, ((abs_y, abs_y), (abs_x, abs_x), (0, 0)), mode='reflect')

    height, width = img_array.shape[:2]

    start_y = abs_y - current_y_shift
    start_x = abs_x - current_x_shift

    result = padded[start_y:start_y + height, start_x:start_x + width]

    return result, current_y_shift, current_x_shift

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_dir = os.path.join(base_dir, "output")

    input_path = os.path.join(output_dir, "averaged_image_scaled.bmp")
    output_path = os.path.join(output_dir, "averaged_image_scaled_shifted_mirror.bmp")

    print("Loading averaged_image_scaled.bmp...")
    img = Image.open(input_path)
    img_array = np.array(img)
    print(f"Image shape: {img_array.shape}")

    print("\nApplying 10000 random pixel shifts with mirror padding...")
    shifted_array, y_shift, x_shift = random_pixel_shift_mirror(img_array, iterations=10000, max_shift=50)

    result = Image.fromarray(shifted_array)
    result.save(output_path)

    print(f"\nFinal shift: (y={y_shift}, x={x_shift})")
    print(f"Saved to: {output_path}")
