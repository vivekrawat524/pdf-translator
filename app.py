from flask import Flask, request, render_template, jsonify
import os
from transformers import pipeline
import PyPDF2

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Use Spanish to English translator
translator = pipeline("translation", model="Helsinki-NLP/opus-mt-es-en")

@app.route('/', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        file = request.files.get('file')
        in_lang = request.form.get('in_lang')
        out_lang = request.form.get('out_lang')

        if not file or not in_lang or not out_lang:
            return "Missing file or language input", 400

        file_path = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
        file.save(file_path)

        try:
            with open(file_path, 'rb') as f:
                reader = PyPDF2.PdfReader(f)
                text = ""
                for page in reader.pages:
                    text += page.extract_text() or ""
        except Exception as e:
            return f"Error reading PDF: {str(e)}", 500

        os.remove(file_path)

        if not text.strip():
            return "No text found in PDF", 400

        try:
            translated = translator(text, max_length=512)[0]['translation_text']
        except Exception as e:
            return f"Translation failed: {str(e)}", 500

        return f"<h2>Translated Text:</h2><p>{translated}</p>"

    return render_template('upload.html')

if __name__ == '__main__':
    app.run(debug=True)
