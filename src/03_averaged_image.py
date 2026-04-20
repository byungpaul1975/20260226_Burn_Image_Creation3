import os
import numpy as np
from PIL import Image

def create_averaged_image(input_dir: str, output_path: str) -> None:
    """
    Stack all images and create an averaged image (pixel-wise average).
    """
    image_extensions = {'.bmp', '.png', '.jpg', '.jpeg', '.tiff', '.gif'}

    images = []

    for filename in sorted(os.listdir(input_dir)):
        ext = os.path.splitext(filename)[1].lower()
        if ext in image_extensions:
            input_path = os.path.join(input_dir, filename)
            img = Image.open(input_path)
            img_array = np.array(img, dtype=np.float32)
            images.append(img_array)
            print(f"Loaded: {filename} (shape: {img_array.shape})")

    if not images:
        print("No images found!")
        return

    stacked = np.stack(images, axis=0)
    print(f"\nStacked shape: {stacked.shape}")

    averaged = np.mean(stacked, axis=0).astype(np.uint8)
    print(f"Averaged shape: {averaged.shape}")

    result = Image.fromarray(averaged)
    result.save(output_path)
    print(f"\nSaved averaged image to: {output_path}")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_dir = os.path.join(base_dir, "input")
    output_dir = os.path.join(base_dir, "output")

    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "averaged_image.bmp")

    print("Creating averaged image from all input images...\n")
    create_averaged_image(input_dir, output_path)
