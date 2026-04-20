import os
import numpy as np
from PIL import Image

def scale_image_to_255(input_path: str, output_path: str) -> None:
    """
    Scale image pixels to 0-255 range using min-max normalization.
    Formula: output = (pixel - min) / (max - min) * 255
    """
    img = Image.open(input_path)
    img_array = np.array(img, dtype=np.float32)

    min_val = img_array.min()
    max_val = img_array.max()

    print(f"Original pixel range: [{min_val:.1f}, {max_val:.1f}]")

    if max_val - min_val > 0:
        scaled = (img_array - min_val) / (max_val - min_val) * 255
    else:
        scaled = np.zeros_like(img_array)

    result_array = scaled.astype(np.uint8)

    print(f"Scaled pixel range: [{result_array.min()}, {result_array.max()}]")

    result = Image.fromarray(result_array)
    result.save(output_path)
    print(f"Saved to: {output_path}")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_dir = os.path.join(base_dir, "output")

    input_path = os.path.join(output_dir, "averaged_image.bmp")
    output_path = os.path.join(output_dir, "averaged_image_scaled.bmp")

    print("Scaling averaged image to 0-255 range...\n")
    scale_image_to_255(input_path, output_path)
