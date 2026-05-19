#!/usr/bin/env python
"""
Application entry point
Run this file to start the EDtech platform
"""

from app import create_app

# Create application instance
app = create_app()

if __name__ == '__main__':
    # Run the application
    app.run(host='0.0.0.0', port=8080, debug=True)