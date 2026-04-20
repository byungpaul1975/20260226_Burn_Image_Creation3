import os
import numpy as np
from PIL import Image

def create_combined_mean_image(input_dir: str, output_path: str) -> None:
    """
    Read all images from input directory, calculate overall mean pixel value,
    and create a single image with all pixels set to that mean.
    """
    image_extensions = {'.bmp', '.png', '.jpg', '.jpeg', '.tiff', '.gif'}

    all_pixels = []
    first_image_size = None

    for filename in sorted(os.listdir(input_dir)):
        ext = os.path.splitext(filename)[1].lower()
        if ext in image_extensions:
            input_path = os.path.join(input_dir, filename)
            img = Image.open(input_path)
            img_array = np.array(img)

            if first_image_size is None:
                first_image_size = img_array.shape

            all_pixels.append(img_array)
            print(f"Loaded: {filename} (shape: {img_array.shape})")

    if not all_pixels:
        print("No images found!")
        return

    combined = np.concatenate([p.reshape(-1, p.shape[-1]) if len(p.shape) == 3 else p.reshape(-1) for p in all_pixels])

    if len(first_image_size) == 3:
        mean_value = combined.mean(axis=0).astype(np.uint8)
        mean_image = np.full(first_image_size, mean_value, dtype=np.uint8)
    else:
        mean_value = int(combined.mean())
        mean_image = np.full(first_image_size, mean_value, dtype=np.uint8)

    result = Image.fromarray(mean_image)
    result.save(output_path)

    print(f"\nCombined mean value (RGB): {mean_value}")
    print(f"Output image size: {first_image_size}")
    print(f"Saved to: {output_path}")

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_dir = os.path.join(base_dir, "input")
    output_dir = os.path.join(base_dir, "output")

    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "combined_mean.bmp")

    create_combined_mean_image(input_dir, output_path)
