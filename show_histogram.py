import os
import numpy as np
from PIL import Image
import matplotlib.pyplot as plt

def show_histogram(image_path: str, save_path: str = None):
    """Display histogram for an image."""
    img = Image.open(image_path)
    img_array = np.array(img)

    title = os.path.basename(image_path)

    fig, axes = plt.subplots(1, 2, figsize=(14, 5))

    # Show image
    axes[0].imshow(img_array)
    axes[0].set_title(title, fontsize=12)
    axes[0].axis('off')

    # Show histogram
    colors = ['red', 'green', 'blue']
    if len(img_array.shape) == 3:
        for i, color in enumerate(colors):
            hist, bins = np.histogram(img_array[:, :, i].flatten(), bins=256, range=(0, 256))
            axes[1].plot(bins[:-1], hist, color=color, alpha=0.7, label=f'{color.upper()} (mean={img_array[:,:,i].mean():.1f})')
        axes[1].legend()
    else:
        hist, bins = np.histogram(img_array.flatten(), bins=256, range=(0, 256))
        axes[1].plot(bins[:-1], hist, color='gray')

    axes[1].set_title('RGB Histogram', fontsize=12)
    axes[1].set_xlabel('Pixel Value (0-255)')
    axes[1].set_ylabel('Frequency')
    axes[1].set_xlim(0, 255)
    axes[1].grid(True, alpha=0.3)

    # Add stats
    stats_text = f"Shape: {img_array.shape}\nMin: {img_array.min()}, Max: {img_array.max()}"
    axes[1].text(0.98, 0.98, stats_text, transform=axes[1].transAxes,
                 fontsize=10, verticalalignment='top', horizontalalignment='right',
                 bbox=dict(boxstyle='round', facecolor='wheat', alpha=0.5))

    plt.tight_layout()

    if save_path:
        plt.savefig(save_path, dpi=150, bbox_inches='tight')
        print(f"Saved histogram to: {save_path}")

    plt.show()
    return fig

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(base_dir, "output")

    # Find Final* images
    for filename in os.listdir(output_dir):
        if filename.startswith("Final") and filename.endswith(".bmp"):
            image_path = os.path.join(output_dir, filename)
            save_path = os.path.join(output_dir, filename.replace(".bmp", "_histogram.png"))
            print(f"\nProcessing: {filename}")
            show_histogram(image_path, save_path)
