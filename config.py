# config.py (CORRECTED for absolute path and file creation)
import os

# Define the base directory (where app.py is located)
# os.path.abspath gets the full path to the directory containing this file.
basedir = os.path.abspath(os.path.dirname(__file__))

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your_super_secret_key_here'
    
    # CRITICAL FIX: Use an absolute path for the database file.
    # The triple slash (///) is required by SQLite connection strings.
    # This guarantees the site.db file is created right in the project root.
    SQLALCHEMY_DATABASE_URI = 'sqlite:///' + os.path.join(basedir, 'site.db')
    
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Ensure UPLOAD_FOLDER is also correctly defined using the absolute path
    UPLOAD_FOLDER = os.path.join(basedir, 'uploads')