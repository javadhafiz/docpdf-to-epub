from flask import Flask, request, send_file, render_template
from docx import Document
from pypdf import PdfReader
from ebooklib import epub
from pdf2image import convert_from_path
import pytesseract
import os, re

app = Flask(__name__)

def clean_text(text):
    text = re.sub(r'\n+', '\n', text)
    text = re.sub(r'\s+', ' ', text)
    return text.strip()

def docx_to_text(file_path):
    doc = Document(file_path)
    return "\n".join([para.text for para in doc.paragraphs if para.text])

def pdf_to_text(file_path, use_ocr=True):
    text = ""
    try:
        reader = PdfReader(file_path)
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
    except:
        extracted = ""

    if use_ocr and (not text.strip()):
        images = convert_from_path(file_path)
        for i, img in enumerate(images):
            ocr_text = pytesseract.image_to_string(img, lang="eng")
            text += ocr_text + "\n"

    return clean_text(text)

def create_epub(text, output_file):
    book = epub.EpubBook()
    book.set_identifier('id123456')
    book.set_title('Converted Book')
    book.set_language('en')

    chunks = [text[i:i+2000] for i in range(0, len(text), 2000)]
    chapters = []

    for i, chunk in enumerate(chunks, 1):
        chapter = epub.EpubHtml(title=f'Chapter {i}', file_name=f'chap_{i}.xhtml', lang='en')
        chapter.content = f"<h2>Chapter {i}</h2><p>{chunk.replace('\n','<br>')}</p>"
        book.add_item(chapter)
        chapters.append(chapter)

    book.toc = tuple(chapters)
    book.add_item(epub.EpubNcx())
    book.add_item(epub.EpubNav())

    for c in chapters:
        book.add_item(c)

    epub.write_epub(output_file, book)

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        file = request.files['file']
        filename = file.filename
        file.save(filename)

        if filename.endswith('.docx'):
            text = docx_to_text(filename)
        elif filename.endswith('.pdf'):
            text = pdf_to_text(filename, use_ocr=True)
        else:
            return "Only DOCX or PDF allowed"

        epub_file = "converted.epub"
        create_epub(text, epub_file)
        os.remove(filename)
        return send_file(epub_file, as_attachment=True)

    return render_template("index.html")

if __name__ == "__main__":
    app.run(debug=True)
