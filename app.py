from flask import Flask, render_template, request, send_file
from PIL import Image, ImageEnhance, ImageFilter
import pytesseract
from docx import Document
import os
from datetime import datetime

app = Flask(__name__)
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"
OUTPUT_FOLDER = "outputs"
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

def preprocess_image(img_path):
    img = Image.open(img_path).convert("L")
    img = img.filter(ImageFilter.SHARPEN)
    img = ImageEnhance.Contrast(img).enhance(2)
    return img

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        images = request.files.getlist('images')
        wordname = request.form.get('wordname', '').strip() or f"OCR_Output_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        doc = Document()

        for idx, image_file in enumerate(images):
            if not image_file.filename:
                continue

            img_path = os.path.join(OUTPUT_FOLDER, image_file.filename)
            image_file.save(img_path)

            try:
                processed_img = preprocess_image(img_path)
                width, height = processed_img.size

                # Split image vertically (left & right halves)
                left_half = processed_img.crop((0, 0, width // 2, height))
                right_half = processed_img.crop((width // 2, 0, width, height))

                custom_config = r'--oem 3 --psm 1 -c preserve_interword_spaces=1'

                # OCR left column
                left_text = pytesseract.image_to_string(left_half, lang='eng', config=custom_config)
                left_text = left_text.encode("utf-8", "ignore").decode("utf-8")

                # OCR right column
                right_text = pytesseract.image_to_string(right_half, lang='eng', config=custom_config)
                right_text = right_text.encode("utf-8", "ignore").decode("utf-8")

                # Add left column to Page 1
                doc.add_heading(f"Image {idx+1} - Left Column", level=2)
                doc.add_paragraph(left_text)
                doc.add_page_break()

                # Add right column to Page 2
                doc.add_heading(f"Image {idx+1} - Right Column", level=2)
                doc.add_paragraph(right_text)
                doc.add_page_break()

            except Exception as e:
                doc.add_paragraph(f"Error processing {image_file.filename}: {str(e)}")

            finally:
                if os.path.exists(img_path):
                    os.remove(img_path)

        word_path = os.path.join(OUTPUT_FOLDER, f"{wordname}.docx")
        doc.save(word_path)
        return send_file(word_path, as_attachment=True)

    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)
