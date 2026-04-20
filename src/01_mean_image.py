import os
import numpy as np
from PIL import Image

def create_mean_image(input_path: str, output_path: str) -> None:
    """
    Read an image and create a new image where all pixels are set to the mean value.
    """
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
    print(f"Created: {output_path} (mean: {mean_value})")

def process_all_images(input_dir: str, output_dir: str) -> None:
    """
    Process all images in input directory and save mean images to output directory.
    """
    os.makedirs(output_dir, exist_ok=True)

    image_extensions = {'.bmp', '.png', '.jpg', '.jpeg', '.tiff', '.gif'}

    for filename in os.listdir(input_dir):
        ext = os.path.splitext(filename)[1].lower()
        if ext in image_extensions:
            input_path = os.path.join(input_dir, filename)
            output_path = os.path.join(output_dir, filename)
            create_mean_image(input_path, output_path)

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_dir = os.path.join(base_dir, "input")
    output_dir = os.path.join(base_dir, "output")

    process_all_images(input_dir, output_dir)
    print("\nAll images processed!")
