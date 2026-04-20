from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN
import os

def add_title_slide(prs, title, subtitle):
    slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(slide_layout)

    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(2.5), Inches(9), Inches(1.5))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(44)
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER

    subtitle_box = slide.shapes.add_textbox(Inches(0.5), Inches(4), Inches(9), Inches(1))
    tf = subtitle_box.text_frame
    p = tf.paragraphs[0]
    p.text = subtitle
    p.font.size = Pt(24)
    p.alignment = PP_ALIGN.CENTER

def add_content_slide(prs, title, content_list):
    slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(slide_layout)

    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.3), Inches(9), Inches(1))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(32)
    p.font.bold = True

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

def add_image_slide(prs, title, image_path, caption=""):
    slide_layout = prs.slide_layouts[6]
    slide = prs.slides.add_slide(slide_layout)

    title_box = slide.shapes.add_textbox(Inches(0.5), Inches(0.2), Inches(9), Inches(0.7))
    tf = title_box.text_frame
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(28)
    p.font.bold = True

    if os.path.exists(image_path):
        slide.shapes.add_picture(image_path, Inches(0.5), Inches(1.0), width=Inches(9))

    if caption:
        caption_box = slide.shapes.add_textbox(Inches(0.5), Inches(6.5), Inches(9), Inches(0.5))
        tf = caption_box.text_frame
        p = tf.paragraphs[0]
        p.text = caption
        p.font.size = Pt(14)
        p.alignment = PP_ALIGN.CENTER

def create_histogram_presentation():
    prs = Presentation()
    prs.slide_width = Inches(10)
    prs.slide_height = Inches(7.5)

    # Slide 1: Title
    add_title_slide(
        prs,
        "Image Scaling & Histogram Analysis",
        "Burn Image Post-Processing Report\nByung Geun Jun | MR Display Hardware Team"
    )

    # Slide 2: Overview
    add_content_slide(prs, "Overview", [
        "Objective: Post-process burn-in test images for display evaluation",
        "Input: Final averaged image with millions of random pixel shifts",
        "Process: Scale pixel values from 0-200 range to 0-255 range",
        "Output: Scaled image with full dynamic range utilization",
        "Analysis: RGB histogram to verify pixel distribution"
    ])

    # Slide 3: Input Image Details
    add_content_slide(prs, "Input Image: Final Averaged Image", [
        "File: Final_averaged_image_millions_shift.bmp",
        "Resolution: 2288 x 2412 pixels (RGB)",
        "Processing applied:",
        "   - Pixel-wise averaging of 10 source images",
        "   - Scaled to 0-255 range",
        "   - 5 million random pixel shifts with mirror padding",
        "Original pixel range: [6, 255]"
    ])

    # Slide 4: Scaling Process
    add_content_slide(prs, "Scaling Process: 0-200 to 0-255", [
        "Formula: scaled_pixel = (original_pixel / 200) × 255",
        "Purpose: Expand dynamic range for display testing",
        "Input range: 0-200 grayscale levels",
        "Output range: 0-255 (full 8-bit range)",
        "Clipping: Values > 255 are clipped to 255",
        "Result: Enhanced contrast and brightness"
    ])

    # Slide 5: Output Image Statistics
    add_content_slide(prs, "Output Image Statistics", [
        "File: Final_averaged_image_millions_shift_scaled_255.bmp",
        "Resolution: 2288 x 2412 pixels (RGB)",
        "Pixel Range: [7, 255]",
        "Channel Statistics:",
        "   - Red (R) Mean: 156.5",
        "   - Green (G) Mean: 148.6",
        "   - Blue (B) Mean: 135.4",
        "Dynamic range fully utilized (0-255)"
    ])

    # Slide 6: Histogram Image
    base_dir = os.path.dirname(os.path.abspath(__file__))
    histogram_path = os.path.join(base_dir, "output", "Final_averaged_image_millions_shift_scaled_255_histogram.png")
    add_image_slide(
        prs,
        "RGB Histogram Analysis",
        histogram_path,
        "Left: Scaled image preview | Right: RGB channel distribution"
    )

    # Slide 7: Histogram Interpretation
    add_content_slide(prs, "Histogram Interpretation", [
        "Red Channel: Highest mean (156.5) - warm color bias",
        "Green Channel: Mid-range mean (148.6)",
        "Blue Channel: Lowest mean (135.4)",
        "Distribution: Smooth continuous curve across 0-255",
        "Peak regions indicate dominant pixel values",
        "Full range utilization confirms successful scaling"
    ])

    # Slide 8: Technical Implementation
    add_content_slide(prs, "Technical Implementation", [
        "Language: Python 3.8",
        "Libraries used:",
        "   - NumPy: Array operations and scaling",
        "   - Pillow (PIL): Image I/O",
        "   - Matplotlib: Histogram visualization",
        "Processing time: < 1 second",
        "Output format: BMP (lossless)"
    ])

    # Slide 9: Summary
    add_content_slide(prs, "Summary", [
        "Successfully scaled burn-in test image to full 8-bit range",
        "RGB histogram confirms proper pixel distribution",
        "Image ready for display burn-in evaluation",
        "All processing steps documented and reproducible",
        "Output files:",
        "   - Final_averaged_image_millions_shift_scaled_255.bmp",
        "   - Final_averaged_image_millions_shift_scaled_255_histogram.png"
    ])

    return prs

if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    output_dir = os.path.join(base_dir, "output")
    os.makedirs(output_dir, exist_ok=True)

    print("Creating PowerPoint presentation...")
    prs = create_histogram_presentation()

    output_path = os.path.join(output_dir, "Image_Scaling_Histogram_Analysis.pptx")
    prs.save(output_path)
    print(f"Saved to: {output_path}")
