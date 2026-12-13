"""
Personalized AI Tutor - Main Application Entry Point

This module initializes and runs the Flask application for the AI tutoring system.
It sets up environment variables, configures the app, and starts the development server.
"""

import os
from dotenv import load_dotenv
from app import create_app

# Load environment variables from .env file
load_dotenv()

def main():
    """
    Main function to create and run the Flask application.
    
    Sets up the application, validates environment variables,
    and starts the development server.
    """
    # Create the Flask application
    app = create_app()
    
    # Validate required environment variables
    if not os.getenv('GROQ_API_KEY'):
        print("⚠️  Warning: GROQ_API_KEY not found in environment variables.")
        print("   Please create a .env file with your Groq API key.")
        print("   Example: GROQ_API_KEY=your_api_key_here")
    
    # Run the application
    if __name__ == '__main__':
        app.run(
            host='0.0.0.0',
            port=5000,
            debug=True
        )

if __name__ == '__main__':
    main() 