from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
import os

def add_title_slide(prs, title, subtitle):
    slide_layout = prs.slide_layouts[6]  # Blank
    slide = prs.slides.add_slide(slide_layout)

    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(9), Inches(1.5))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(44)
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER

    # Subtitle
    subtitle_box = slide.shapes.add_textbox(Inches(0.5), Inches(4), Inches(9), Inches(1))
    tf = subtitle_box.text_frame
    p = tf.paragraphs[0]
    p.text = subtitle
    p.font.size = Pt(24)
    p.alignment = PP_ALIGN.CENTER

def add_content_slide(prs, title, content_list):
    slide_layout = prs.slide_layouts[6]  # Blank
    slide = prs.slides.add_slide(slide_layout)

    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(1))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(32)
    p.font.bold = True

    # Content
    content_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.3), Inches(9), Inches(5.5))
    tf = content_box.text_frame
    tf.word_wrap = True

    for i, item in enumerate(content_list):
        if i == 0:
            p = tf.paragraphs[0]
        else:
            p = tf.add_paragraph()
        p.text = f"• {item}"
        p.font.size = Pt(20)
        p.space_after = Pt(12)

def add_code_slide(prs, title, description, code):
    slide_layout = prs.slide_layouts[6]  # Blank
    slide = prs.slides.add_slide(slide_layout)

    # Title
    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(0.7))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(28)
    p.font.bold = True

    # Description
    desc_box = slide.shapes.add_textbox(Inches(0.5), Inches(1), Inches(9), Inches(0.8))
    tf = desc_box.text_frame
    p = tf.paragraphs[0]
    p.text = description
    p.font.size = Pt(18)

    # Code box
    code_box = slide.shapes.add_textbox(Inches(0.5), Inches(1.9), Inches(9), Inches(4.5))
    tf = code_box.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = code
    p.font.size = Pt(12)
    p.font.name = "Consolas"

def create_presentation():
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    # Slide 1: Title
    add_title_slide(
        prs,
        "Burn Image Creation Pipeline",
        "Image Processing Workflow Documentation\nByung Geun Jun | MR Display Hardware Team"
    )

    # Slide 2: Overview
    add_content_slide(prs, "Project Overview", [
        "Objective: Create processed burn-in test images for display evaluation",
        "Input: 10 BMP images (2288 x 2412 pixels, RGB)",
        "   - 5 Workbook Text images",
        "   - 5 Game images",
        "Output: Various processed images for burn-in testing",
        "Tools: Python, NumPy, Pillow (PIL)"
    ])

    # Slide 3: Processing Pipeline
    add_content_slide(prs, "Processing Pipeline", [
        "Step 1: Calculate mean pixel values for each image",
        "Step 2: Normalize and scale images to 0-255 range",
        "Step 3: Create combined averaged image (pixel-wise average)",
        "Step 4: Scale averaged image to full 0-255 range",
        "Step 5: Apply random pixel shifts (10,000 iterations)",
        "Step 6: Apply mirror padding for seamless edges",
        "Step 7: Apply millions of random shifts for final output"
    ])

    # Slide 4: Mean Image Creation
    add_code_slide(
        prs,
        "Step 1: Mean Image Creation",
        "Create uniform color images using mean pixel values from each input image.",
        """# Calculate mean for each image
img_array = np.array(img)

if len(img_array.shape) == 3:  # RGB image
    mean_value = img_array.mean(axis=(0, 1)).astype(np.uint8)
    mean_image = np.full_like(img_array, mean_value)

# Results: Each image converted to uniform color
# Example: [149, 136, 125], [152, 141, 131], ..."""
    )

    # Slide 5: Normalization
    add_code_slide(
        prs,
        "Step 2: Normalization & Scaling",
        "Normalize pixel values and scale to 0-255 range for enhanced contrast.",
        """# Min-Max Normalization Formula
# output = (pixel - min) / (max - min) * 255

min_val = img_array.min()
max_val = img_array.max()

if max_val - min_val > 0:
    normalized = (img_array - min_val) / (max_val - min_val) * 255

# Example: [0, 253] -> [0, 255] (contrast enhancement)"""
    )

    # Slide 6: Combined Averaged Image
    add_code_slide(
        prs,
        "Step 3: Combined Averaged Image",
        "Stack all 10 images and calculate pixel-wise average.",
        """# Stack all images
images = []  # Load all 10 images
stacked = np.stack(images, axis=0)
# Shape: (10, 2288, 2412, 3)

# Calculate pixel-wise mean
averaged = np.mean(stacked, axis=0).astype(np.uint8)
# Shape: (2288, 2412, 3)

# Result: Single image representing average of all inputs"""
    )

    # Slide 7: Scaling Averaged Image
    add_content_slide(prs, "Step 4: Scaling Averaged Image", [
        "Original pixel range: [9, 195]",
        "After scaling: [0, 255]",
        "Formula: output = (pixel - 9) / (195 - 9) × 255",
        "Result: Enhanced contrast utilizing full dynamic range",
        "Output file: averaged_image_scaled.bmp"
    ])

    # Slide 8: Random Pixel Shift
    add_code_slide(
        prs,
        "Step 5: Random Pixel Shift",
        "Apply random 1-pixel shifts in 4 directions (up, down, left, right).",
        """# Random walk simulation
for i in range(10000):
    direction = random.choice(['up', 'down', 'left', 'right'])

    if direction == 'up' and y_shift > -50:
        y_shift -= 1
    elif direction == 'down' and y_shift < 50:
        y_shift += 1
    # ... similar for left/right

# Constraint: Maximum shift limited to ±50 pixels"""
    )

    # Slide 9: Edge Handling - Blending
    add_code_slide(
        prs,
        "Step 6: Edge Handling - Blending",
        "Blend wrapped edges to create smooth transitions (initial approach).",
        """# Gradient blending at edges
blend_width = 30  # pixels

for i in range(blend_width):
    alpha = i / blend_width
    result[i] = result[i] * alpha + result[shift + i] * (1 - alpha)

# Problem: Still shows some artifacts at boundaries"""
    )

    # Slide 10: Mirror Padding
    add_code_slide(
        prs,
        "Step 7: Mirror Padding (Final Solution)",
        "Use reflection padding for seamless edge handling.",
        """# Mirror padding approach
padded = np.pad(img_array,
                ((abs_y, abs_y), (abs_x, abs_x), (0, 0)),
                mode='reflect')

# Crop to original size after shifting
height, width = img_array.shape[:2]
start_y = abs_y - current_y_shift
start_x = abs_x - current_x_shift
result = padded[start_y:start_y + height, start_x:start_x + width]

# Result: Clean edges with natural mirror reflection"""
    )

    # Slide 11: Millions of Iterations
    add_code_slide(
        prs,
        "Step 8: Optimized Million-Scale Processing",
        "Vectorized computation for 5 million random shifts.",
        """# Vectorized random walk (NumPy optimization)
iterations = 5_000_000
shift_choices = np.random.choice(4, size=iterations)

y_moves = np.zeros(iterations, dtype=np.int32)
y_moves[shift_choices == 0] = -1  # up
y_moves[shift_choices == 1] = 1   # down

y_cumsum = np.clip(np.cumsum(y_moves), -50, 50)
final_y_shift = int(y_cumsum[-1])

# Result: (y=50, x=-50) - reached maximum bounds"""
    )

    # Slide 12: Output Files Summary
    add_content_slide(prs, "Output Files Summary", [
        "averaged_image.bmp - Pixel-wise averaged image from all inputs",
        "averaged_image_scaled.bmp - Scaled to 0-255 range",
        "averaged_image_scaled_shifted.bmp - With blend edge handling",
        "averaged_image_scaled_shifted_mirror.bmp - With mirror padding",
        "averaged_image_millions_shift.bmp - 5M iterations with mirror padding",
        "Individual processed images in output folder"
    ])

    # Slide 13: Conclusion
    add_content_slide(prs, "Conclusion", [
        "Successfully created burn-in test images through multi-step processing",
        "Key techniques applied:",
        "   - Mean calculation and normalization",
        "   - Pixel-wise image averaging",
        "   - Random walk pixel shifting",
        "   - Mirror padding for artifact-free edges",
        "Optimized for large-scale iterations (millions of shifts)",
        "All outputs saved in BMP format for display testing"
    ])

    return prs

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    output_dir = os.path.join(base_dir, "output")
    os.makedirs(output_dir, exist_ok=True)

    print("Creating PowerPoint presentation...")
    prs = create_presentation()

    output_path = os.path.join(output_dir, "Burn_Image_Creation_Pipeline.pptx")
    prs.save(output_path)
    print(f"Saved to: {output_path}")
