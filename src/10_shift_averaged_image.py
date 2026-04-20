import os
import numpy as np
from PIL import Image

def blend_edges(img_array: np.ndarray, y_shift: int, x_shift: int, blend_width: int = 30) -> np.ndarray:
    """
    Blend the wrapped edges to create smooth transitions.
    """
    result = img_array.copy().astype(np.float32)
    height, width = result.shape[:2]

    if y_shift > 0:
        for i in range(min(blend_width, y_shift)):
            alpha = i / blend_width
            result[i] = result[i] * alpha + result[y_shift + i] * (1 - alpha)
    elif y_shift < 0:
        y_shift_abs = abs(y_shift)
        for i in range(min(blend_width, y_shift_abs)):
            alpha = i / blend_width
            idx = height - 1 - i
            result[idx] = result[idx] * alpha + result[height - y_shift_abs - 1 - i] * (1 - alpha)

    if x_shift > 0:
        for i in range(min(blend_width, x_shift)):
            alpha = i / blend_width
            result[:, i] = result[:, i] * alpha + result[:, x_shift + i] * (1 - alpha)
    elif x_shift < 0:
        x_shift_abs = abs(x_shift)
        for i in range(min(blend_width, x_shift_abs)):
            alpha = i / blend_width
            idx = width - 1 - i
            result[:, idx] = result[:, idx] * alpha + result[:, width - x_shift_abs - 1 - i] * (1 - alpha)

    return result.astype(np.uint8)

def random_pixel_shift_seamless(img_array: np.ndarray, iterations: int = 10000, max_shift: int = 50) -> tuple:
    """
    Apply random 1-pixel shifts with seamless edge blending.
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

    result = img_array.copy()
    if current_y_shift != 0:
        result = np.roll(result, current_y_shift, axis=0)
    if current_x_shift != 0:
        result = np.roll(result, current_x_shift, axis=1)

    if current_y_shift != 0 or current_x_shift != 0:
        result = blend_edges(result, current_y_shift, current_x_shift)

    return result, current_y_shift, current_x_shift

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_dir = os.path.join(base_dir, "output")

    input_path = os.path.join(output_dir, "averaged_image_scaled.bmp")
    output_path = os.path.join(output_dir, "averaged_image_scaled_shifted.bmp")

    print("Loading averaged_image_scaled.bmp...")
    img = Image.open(input_path)
    img_array = np.array(img)
    print(f"Image shape: {img_array.shape}")

    print("\nApplying 10000 random pixel shifts (max 50 pixels)...")
    shifted_array, y_shift, x_shift = random_pixel_shift_seamless(img_array, iterations=10000, max_shift=50)

    result = Image.fromarray(shifted_array)
    result.save(output_path)

    print(f"\nFinal shift: (y={y_shift}, x={x_shift})")
    print(f"Saved to: {output_path}")
