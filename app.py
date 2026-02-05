from flask import Flask, render_template, request, send_file, flash, redirect, url_for
from PIL import Image
import os
from docx import Document
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import letter
from io import BytesIO
from pdf2docx import Converter

app = Flask(__name__, static_folder="static")

UPLOAD_FOLDER = "uploads"
OUTPUT_FOLDER = "outputs"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload():
    files = request.files.getlist("files")
    conversion = request.form.get("conversion")

    if not files or all(not f for f in files):
        flash("No files uploaded")
        return redirect(url_for('index'))

    converted_files = []

    for file in files:
        if not file:
            continue

        input_path = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(input_path)

        if conversion == "jpg_to_pdf":
            image = Image.open(input_path)
            output_path = os.path.join(OUTPUT_FOLDER, f"converted_{file.filename}.pdf")
            image.convert("RGB").save(output_path)
            converted_files.append(output_path)

        elif conversion == "word_to_pdf":
            doc = Document(input_path)
            output_path = os.path.join(OUTPUT_FOLDER, f"converted_{os.path.splitext(file.filename)[0]}.pdf")
            pdf_buffer = BytesIO()
            c = canvas.Canvas(pdf_buffer, pagesize=letter)
            width, height = letter

            for para in doc.paragraphs:
                c.drawString(72, height - 72, para.text)
                height -= 14
                if height < 72:
                    c.showPage()
                    height = letter[1]

            c.save()
            with open(output_path, 'wb') as f:
                f.write(pdf_buffer.getvalue())
            converted_files.append(output_path)

        elif conversion == "pdf_to_word":
            output_path = os.path.join(OUTPUT_FOLDER, f"converted_{os.path.splitext(file.filename)[0]}.docx")
            cv = Converter(input_path)
            cv.convert(output_path, start=0, end=None)
            cv.close()
            converted_files.append(output_path)

        else:
            flash(f"Unsupported conversion for {file.filename}")
            continue

    if len(converted_files) == 1:
        return send_file(converted_files[0], as_attachment=True)
    else:
        # For multiple files, you might want to zip them or handle differently
        # For simplicity, return the first one or implement zip download
        return send_file(converted_files[0], as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)