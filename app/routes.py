
"""
Flask Routes Module

This module defines all the API endpoints for the AI tutor application.
It handles file uploads, chat queries, model selection, and system management.
"""

import os
import json

from flask import Blueprint, request, jsonify, render_template, current_app
from werkzeug.utils import secure_filename

from app.document_processor import DocumentProcessor
from app.vector_store import VectorStore
from app.rag_chain import RAGChain


# Create blueprint
main_bp = Blueprint('main', __name__)


# Global instances
vector_store = None
rag_chain = None
document_processor = None


def initialize_components():
    """Initialize global components if not already done."""

    global vector_store, rag_chain, document_processor

    if vector_store is None:
        vector_store = VectorStore()

    if rag_chain is None:
        rag_chain = RAGChain(vector_store)

    if document_processor is None:
        document_processor = DocumentProcessor()


@main_bp.route('/')
def index():
    """Render the main application page."""

    return render_template('index.html')


# --------------------------------------------------
# FILE UPLOAD ROUTE
# --------------------------------------------------

@main_bp.route('/api/upload', methods=['POST'])
def upload_file():
    """
    Handle file upload and process it for vector storage.

    Supported formats are determined by DocumentProcessor.

    Returns:
        JSON response with upload status and processing results.
    """

    initialize_components()

    filepath = None

    try:

        # Check if file was uploaded
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400

        file = request.files['file']

        # Check if file was selected
        if not file or file.filename == '':
            return jsonify({'error': 'No file selected'}), 400

        # Validate file format
        _, ext = os.path.splitext(file.filename.lower())

        if ext not in document_processor.supported_formats:

            supported = ', '.join(
                document_processor.supported_formats.keys()
            )

            return jsonify({
                'error': (
                    f'Unsupported file format: {ext}. '
                    f'Supported formats: {supported}'
                )
            }), 400

        # Secure filename
        filename = secure_filename(file.filename)

        if not filename:
            return jsonify({'error': 'Invalid filename'}), 400

        # Save uploaded file
        upload_folder = current_app.config['UPLOAD_FOLDER']

        os.makedirs(upload_folder, exist_ok=True)

        filepath = os.path.join(upload_folder, filename)

        file.save(filepath)

        # Extract text from document
        text = document_processor.extract_text(filepath)

        if not text:
            return jsonify({
                'error': 'Could not extract readable text from file'
            }), 400

        # Split extracted text into chunks
        chunks = document_processor.chunk_text(text)

        if not chunks:
            return jsonify({
                'error': 'No readable content found to process'
            }), 400

        # Prepare document metadata
        metadata = [
            {
                'source': filename,
                'chunk_id': i
            }
            for i in range(len(chunks))
        ]

        # Add chunks to FAISS vector store
        print(
            f"Adding {len(chunks)} chunks to vector store "
            f"from file: {filename}"
        )

        vector_store.add_documents(chunks, metadata)

        return jsonify({
            'success': True,
            'message': f'File "{filename}" processed successfully',
            'chunks_added': len(chunks),
            'total_documents': vector_store.get_document_count()
        })

    except Exception as e:

        print(f"Upload error: {str(e)}")

        return jsonify({
            'error': f'Upload failed: {str(e)}'
        }), 500

    finally:

        # Remove temporary uploaded file
        if filepath and os.path.exists(filepath):

            try:
                os.remove(filepath)

            except OSError as cleanup_error:
                print(
                    f"Could not remove temporary file: "
                    f"{cleanup_error}"
                )


# --------------------------------------------------
# CHAT ROUTE
# --------------------------------------------------

@main_bp.route('/api/chat', methods=['POST'])
def chat():
    """
    Handle chat queries using RAG.

    Expected JSON data:
    - message: User's question
    - model: Optional model to use.
    """

    initialize_components()

    try:

        data = request.get_json()

        if not data or 'message' not in data:
            return jsonify({'error': 'No message provided'}), 400

        message = data['message'].strip()

        if not message:
            return jsonify({'error': 'Empty message'}), 400

        # Change model if specified
        if 'model' in data and data['model']:
            rag_chain.change_model(data['model'])

        # Process query
        response = rag_chain.query(message)

        return jsonify(response)

    except Exception as e:

        return jsonify({
            'error': f'Chat failed: {str(e)}'
        }), 500


# --------------------------------------------------
# MODEL ROUTE
# --------------------------------------------------

@main_bp.route('/api/models', methods=['GET'])
def get_models():
    """Get list of available Groq models."""

    initialize_components()

    try:

        models = rag_chain.get_available_models()

        return jsonify({
            'models': models,
            'current_model': rag_chain.model_name
        })

    except Exception as e:

        return jsonify({
            'error': f'Failed to get models: {str(e)}'
        }), 500


# --------------------------------------------------
# STATISTICS ROUTE
# --------------------------------------------------

@main_bp.route('/api/stats', methods=['GET'])
def get_stats():
    """Get system statistics."""

    initialize_components()

    try:

        stats = rag_chain.get_chain_stats()

        return jsonify(stats)

    except Exception as e:

        return jsonify({
            'error': f'Failed to get stats: {str(e)}'
        }), 500


# --------------------------------------------------
# CLEAR MEMORY ROUTE
# --------------------------------------------------

@main_bp.route('/api/clear-memory', methods=['POST'])
def clear_memory():
    """Clear conversation memory."""

    initialize_components()

    try:

        rag_chain.clear_memory()

        return jsonify({
            'success': True,
            'message': 'Memory cleared'
        })

    except Exception as e:

        return jsonify({
            'error': f'Failed to clear memory: {str(e)}'
        }), 500


# --------------------------------------------------
# CLEAR DOCUMENTS ROUTE
# --------------------------------------------------

@main_bp.route('/api/clear-documents', methods=['POST'])
def clear_documents():
    """Clear all documents from vector store."""

    initialize_components()

    try:

        vector_store.clear()

        return jsonify({
            'success': True,
            'message': 'All documents cleared'
        })

    except Exception as e:

        return jsonify({
            'error': f'Failed to clear documents: {str(e)}'
        }), 500


# --------------------------------------------------
# HEALTH CHECK ROUTE
# --------------------------------------------------

@main_bp.route('/api/health', methods=['GET'])
def health_check():
    """Check whether the AI Tutor application is running."""

    try:

        api_key = os.getenv('GROQ_API_KEY')

        if not api_key:

            return jsonify({
                'status': 'warning',
                'message': 'GROQ_API_KEY not found in environment'
            }), 200

        return jsonify({
            'status': 'healthy',
            'message': 'AI Tutor is running'
        })

    except Exception as e:

        return jsonify({
            'status': 'error',
            'message': f'Health check failed: {str(e)}'
        }), 500
