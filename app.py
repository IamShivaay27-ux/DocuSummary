import os
import logging
from flask import Flask, render_template, request, jsonify, flash, redirect, url_for
from werkzeug.utils import secure_filename
from werkzeug.middleware.proxy_fix import ProxyFix
import uuid
from document_processor import DocumentProcessor
from summary_generator import SummaryGenerator

# Configure logging
logging.basicConfig(level=logging.DEBUG)

app = Flask(__name__)
app.secret_key = os.environ.get("SESSION_SECRET", "default_secret_key_for_dev")
app.wsgi_app = ProxyFix(app.wsgi_app, x_proto=1, x_host=1)

# Configuration
UPLOAD_FOLDER = 'uploads'
ALLOWED_EXTENSIONS = {'pdf', 'png', 'jpg', 'jpeg', 'tiff', 'bmp'}
MAX_FILE_SIZE = 16 * 1024 * 1024  # 16MB

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

# Ensure upload directory exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# Initialize processors
document_processor = DocumentProcessor()
summary_generator = SummaryGenerator()

def allowed_file(filename):
    """Check if file extension is allowed"""
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    """Main page with upload interface"""
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    """Handle file upload and processing"""
    try:
        # Check if file was uploaded
        if 'file' not in request.files:
            flash('No file selected', 'error')
            return redirect(url_for('index'))
        
        file = request.files['file']
        
        if file.filename == '':
            flash('No file selected', 'error')
            return redirect(url_for('index'))
        
        if not allowed_file(file.filename):
            flash('File type not supported. Please upload PDF or image files.', 'error')
            return redirect(url_for('index'))
        
        # Get summary length preference
        summary_length = request.form.get('summary_length', 'medium')
        
        # Save file with unique name
        if not file.filename:
            flash('Invalid file name', 'error')
            return redirect(url_for('index'))
        filename = secure_filename(file.filename)
        unique_filename = f"{uuid.uuid4()}_{filename}"
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
        file.save(filepath)
        
        # Extract text from document
        try:
            extracted_text = document_processor.extract_text(filepath)
            
            if not extracted_text.strip():
                flash('No text could be extracted from the document.', 'error')
                os.remove(filepath)  # Clean up
                return redirect(url_for('index'))
            
        except Exception as e:
            logging.error(f"Text extraction error: {str(e)}")
            flash(f'Error extracting text: {str(e)}', 'error')
            os.remove(filepath)  # Clean up
            return redirect(url_for('index'))
        
        # Generate summary
        try:
            summary_data = summary_generator.generate_summary(extracted_text, summary_length)
            
            # Clean up uploaded file
            os.remove(filepath)
            
            return render_template('result.html', 
                                 summary_data=summary_data,
                                 original_filename=filename,
                                 extracted_text=extracted_text,
                                 summary_length=summary_length)
            
        except Exception as e:
            logging.error(f"Summary generation error: {str(e)}")
            flash(f'Error generating summary: {str(e)}', 'error')
            os.remove(filepath)  # Clean up
            return redirect(url_for('index'))
            
    except Exception as e:
        logging.error(f"Upload processing error: {str(e)}")
        flash(f'An error occurred while processing your file: {str(e)}', 'error')
        return redirect(url_for('index'))

@app.errorhandler(413)
def too_large(e):
    """Handle file too large error"""
    flash('File too large. Maximum size is 16MB.', 'error')
    return redirect(url_for('index'))

@app.errorhandler(500)
def internal_error(e):
    """Handle internal server errors"""
    logging.error(f"Internal server error: {str(e)}")
    flash('An internal error occurred. Please try again.', 'error')
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
