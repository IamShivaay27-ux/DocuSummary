# Overview

This is a Document Summary Assistant web application that allows users to upload PDF files or images and generate AI-powered summaries using OpenAI's GPT-5 model. The application extracts text from uploaded documents using OCR (Optical Character Recognition) for images and direct text extraction for PDFs, then generates intelligent summaries with key points and metadata.

The application is designed to help users quickly understand the content of documents without having to read through entire files, making it useful for research, document review, and content analysis.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Frontend Architecture
- **Technology**: HTML/CSS/JavaScript with Bootstrap 5 dark theme
- **Design Pattern**: Server-side rendered templates using Flask's Jinja2 templating engine
- **UI Components**: Single-page application with file upload interface, drag-and-drop functionality, and results display
- **Styling**: Bootstrap-based responsive design with custom CSS for enhanced user experience

## Backend Architecture
- **Framework**: Flask web framework with modular design
- **Architecture Pattern**: Service-oriented architecture with separate processors for different functionalities
- **Core Components**:
  - `DocumentProcessor`: Handles text extraction from PDFs and images
  - `SummaryGenerator`: Manages AI-powered text summarization
  - Main Flask app: Handles routing, file uploads, and request processing

## File Processing Pipeline
- **Upload Handling**: Secure file upload with validation for file types (PDF, PNG, JPG, JPEG, TIFF, BMP) and size limits (16MB)
- **Text Extraction**: 
  - PDF processing using PyPDF2 library
  - Image OCR using Tesseract via pytesseract
- **Content Processing**: Multi-stage summarization including main summary, key points extraction, and metadata generation

## Data Storage
- **File Storage**: Local filesystem storage in 'uploads' directory
- **Session Management**: Flask sessions with configurable secret key
- **No Persistent Database**: Application operates on a per-request basis without permanent data storage

## Security Considerations
- **File Validation**: Strict file type and size validation
- **Secure Filenames**: Uses Werkzeug's secure_filename utility
- **Proxy Support**: ProxyFix middleware for proper header handling behind reverse proxies

# External Dependencies

## AI Services
- **OpenAI API**: Primary dependency for text summarization using GPT-5 model
- **Authentication**: Requires OPENAI_API_KEY environment variable

## Document Processing Libraries
- **PyPDF2**: PDF text extraction and manipulation
- **Tesseract OCR**: Optical character recognition for image-based text extraction
- **pytesseract**: Python wrapper for Tesseract OCR engine
- **Pillow (PIL)**: Image processing and manipulation

## Web Framework Dependencies
- **Flask**: Core web framework for routing and request handling
- **Werkzeug**: WSGI utilities for file handling and security
- **Jinja2**: Template engine (included with Flask)

## Frontend Libraries
- **Bootstrap 5**: CSS framework for responsive UI design
- **Feather Icons**: Icon library for UI elements
- **Bootstrap Agent Dark Theme**: Specialized dark theme from Replit CDN

## System Requirements
- **Tesseract OCR**: Must be installed on the system for image text extraction
- **Python Environment**: Requires Python 3.x with all specified dependencies
- **File System**: Requires write permissions for upload directory creation