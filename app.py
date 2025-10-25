from flask import Flask, render_template, request, send_file
from PIL import Image
import pytesseract
from docx import Document
import os

app = Flask(__name__)

# Tesseract path set (Windows)
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        # Uploaded file
        if 'image' not in request.files:
            return "No file part"
        file = request.files['image']
        if file.filename == '':
            return "No selected file"

        # Save the uploaded file temporarily
        img_path = os.path.join("uploads", file.filename)
        os.makedirs("uploads", exist_ok=True)
        file.save(img_path)

        # OCR processing
        try:
            img = Image.open(img_path)
            text = pytesseract.image_to_string(img)
        except Exception as e:
            return f"Error in processing image: {e}"

        # Save text to Word
        word_name = os.path.join("uploads", "extracted_text.docx")
        doc = Document()
        doc.add_paragraph(text)
        doc.save(word_name)

        # Return Word file to user
        return send_file(word_name, as_attachment=True)

    return render_template('index.html')

if __name__ == "__main__":
    app.run(debug=True)
