import os
import logging
from PIL import Image
import pytesseract
import PyPDF2
from io import BytesIO

class DocumentProcessor:
    """Handle text extraction from PDFs and images using OCR"""
    
    def __init__(self):
        # Configure tesseract path if needed (uncomment if tesseract is not in PATH)
        # pytesseract.pytesseract.tesseract_cmd = '/usr/bin/tesseract'
        pass
    
    def extract_text(self, filepath):
        """
        Extract text from a file (PDF or image)
        
        Args:
            filepath (str): Path to the uploaded file
            
        Returns:
            str: Extracted text content
            
        Raises:
            Exception: If text extraction fails
        """
        try:
            file_extension = os.path.splitext(filepath)[1].lower()
            
            if file_extension == '.pdf':
                return self._extract_from_pdf(filepath)
            elif file_extension in ['.png', '.jpg', '.jpeg', '.tiff', '.bmp']:
                return self._extract_from_image(filepath)
            else:
                raise Exception(f"Unsupported file type: {file_extension}")
                
        except Exception as e:
            logging.error(f"Text extraction failed for {filepath}: {str(e)}")
            raise Exception(f"Failed to extract text: {str(e)}")
    
    def _extract_from_pdf(self, filepath):
        """
        Extract text from PDF file
        
        Args:
            filepath (str): Path to PDF file
            
        Returns:
            str: Extracted text
        """
        try:
            text = ""
            with open(filepath, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                
                # Extract text from all pages
                for page_num in range(len(pdf_reader.pages)):
                    page = pdf_reader.pages[page_num]
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
            
            if not text.strip():
                # If PyPDF2 fails, the PDF might be image-based, try OCR
                logging.info("PyPDF2 extraction failed, attempting OCR on PDF")
                return self._extract_pdf_with_ocr(filepath)
            
            return text.strip()
            
        except Exception as e:
            logging.error(f"PDF extraction error: {str(e)}")
            # Fallback to OCR if PDF parsing fails
            try:
                return self._extract_pdf_with_ocr(filepath)
            except Exception as ocr_error:
                raise Exception(f"Both PDF parsing and OCR failed: {str(e)}, {str(ocr_error)}")
    
    def _extract_pdf_with_ocr(self, filepath):
        """
        Extract text from PDF using OCR (for image-based PDFs)
        
        Args:
            filepath (str): Path to PDF file
            
        Returns:
            str: Extracted text using OCR
        """
        try:
            # This is a simplified approach - in production, you might want to use
            # pdf2image library to convert PDF pages to images first
            # For now, we'll raise an exception to indicate OCR on PDF is not implemented
            raise Exception("OCR extraction from PDF requires additional setup (pdf2image library)")
        except Exception as e:
            raise Exception(f"PDF OCR extraction failed: {str(e)}")
    
    def _extract_from_image(self, filepath):
        """
        Extract text from image file using OCR
        
        Args:
            filepath (str): Path to image file
            
        Returns:
            str: Extracted text using OCR
        """
        try:
            # Open and preprocess image
            image = Image.open(filepath)
            
            # Convert to RGB if necessary
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Enhance image quality for better OCR results
            # You can add more preprocessing here if needed
            
            # Extract text using tesseract
            text = pytesseract.image_to_string(
                image,
                config='--psm 3 --oem 3'  # Page segmentation mode 3, OCR engine mode 3
            )
            
            if not text.strip():
                raise Exception("No text could be detected in the image")
            
            return text.strip()
            
        except Exception as e:
            logging.error(f"Image OCR error: {str(e)}")
            raise Exception(f"OCR extraction failed: {str(e)}")
    
    def validate_extracted_text(self, text):
        """
        Validate that extracted text is meaningful
        
        Args:
            text (str): Extracted text to validate
            
        Returns:
            bool: True if text appears valid
        """
        if not text or not text.strip():
            return False
        
        # Check if text has reasonable length
        if len(text.strip()) < 10:
            return False
        
        # Check if text contains mostly readable characters
        readable_chars = sum(1 for c in text if c.isalnum() or c.isspace() or c in '.,!?;:')
        total_chars = len(text)
        
        if total_chars > 0 and (readable_chars / total_chars) < 0.7:
            return False
        
        return True
