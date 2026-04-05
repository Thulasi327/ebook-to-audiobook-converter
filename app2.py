from flask import Flask, render_template, request, redirect, url_for, send_file
import PyPDF2
import os
from gtts import gTTS
from werkzeug.utils import secure_filename
from googletrans import Translator  # For translation
from datetime import datetime

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads/'

# Dictionary to map language codes to language names
LANGUAGES = {
    'en': 'English',
    'es': 'Spanish',
    'fr': 'French',
    'de': 'German',
    'zh': 'Chinese',
    'ja': 'Japanese',
    'ta': 'Tamil',
    'hi': 'Hindi',        
    'ml': 'Malayalam',    
    'kn': 'Kannada',      
    'te': 'Telugu',       
    'ur': 'Urdu',
     'ko':'Korean'          
}

# Ensure the upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

@app.route('/')
def index():
    return render_template('index.html', languages=LANGUAGES)

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'pdf' not in request.files:
        return "No file part", 400

    file = request.files['pdf']
    if file.filename == '':
        return "No selected file", 400

    if file and file.filename.endswith('.pdf'):
        # Secure the filename and prevent overwriting
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        # Get the selected language from the form
        selected_language = request.form.get('language')
        if selected_language not in LANGUAGES:
            return "Invalid language selection", 400

        # Extract text from the PDF and convert to speech
        try:
            with open(filepath, "rb") as f:
                pdf = PyPDF2.PdfReader(f)
                text = ""
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text

            if not text.strip():
                return "No text found in the PDF", 400

            # Initialize the translator
            translator = Translator()

            # Translate text if the selected language is not English
            if selected_language != 'en':
                translated = translator.translate(text, src='en', dest=selected_language).text
                tts = gTTS(text=translated, lang=selected_language)
            else:
                tts = gTTS(text=text, lang=selected_language)

            # Save the audio file
            audio_filename = filename.rsplit('.', 1)[0] + ".mp3"
            audio_filepath = os.path.join(app.config['UPLOAD_FOLDER'], audio_filename)
            tts.save(audio_filepath)

            return redirect(url_for('download_file', filename=audio_filename))
        except Exception as e:
            return f"Error processing PDF: {str(e)}", 500

    return "Invalid file format. Please upload a PDF.", 400

@app.route('/download/<filename>')
def download_file(filename):
    try:
        return send_file(os.path.join(app.config['UPLOAD_FOLDER'], filename), as_attachment=True)
    except Exception as e:
        return f"Error downloading file: {str(e)}", 500

if __name__ == '__main__':
    app.run(debug=True)
