#!/usr/bin/env python3
"""
Production-ready Flask app for Swiss Vignette Bot
Optimized for deployment on Heroku, Railway, or VPS
"""
import os
from improved_frontend_website import app

if __name__ == '__main__':
    # Get port from environment variable (for Heroku/Railway)
    port = int(os.environ.get('PORT', 5001))
    
    # Run the app
    app.run(
        host='0.0.0.0',
        port=port,
        debug=False  # Set to False for production
    )
