import os
import numpy as np
from PIL import Image

def normalize_and_scale_image(input_path: str, output_path: str) -> None:
    """
    Normalize image pixels and scale to 0-255 range.
    Formula: output = (pixel - min) / (max - min) * 255
    """
    img = Image.open(input_path)
    img_array = np.array(img, dtype=np.float32)

    min_val = img_array.min()
    max_val = img_array.max()

    if max_val - min_val > 0:
        normalized = (img_array - min_val) / (max_val - min_val) * 255
    else:
        normalized = np.zeros_like(img_array)

    result_array = normalized.astype(np.uint8)
    result = Image.fromarray(result_array)
    result.save(output_path)

    print(f"Created: {output_path}")
    print(f"  Original range: [{min_val:.1f}, {max_val:.1f}] -> Scaled to [0, 255]")

def process_all_images(input_dir: str, output_dir: str) -> None:
    """
    Process all images in input directory and save normalized images to output directory.
    """
    os.makedirs(output_dir, exist_ok=True)

    image_extensions = {'.bmp', '.png', '.jpg', '.jpeg', '.tiff', '.gif'}

    for filename in os.listdir(input_dir):
        ext = os.path.splitext(filename)[1].lower()
        if ext in image_extensions:
            input_path = os.path.join(input_dir, filename)
            output_path = os.path.join(output_dir, filename)
            normalize_and_scale_image(input_path, output_path)

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_dir = os.path.join(base_dir, "input")
    output_dir = os.path.join(base_dir, "output")

    process_all_images(input_dir, output_dir)
    print("\nAll images normalized and scaled!")
