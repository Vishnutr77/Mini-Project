# app.py
import os 
# 1. Import render_template from flask (Correct)
from flask import Flask, redirect, url_for, render_template 
from config import Config
from models import db, User 
from werkzeug.utils import secure_filename 

# 2. Import current_user and LoginManager from flask_login (Correct)
from flask_login import LoginManager, current_user # <-- This is the fix!

# Import ALL Blueprints (rest of the file remains the same)
from modules.auth.routes import auth_bp
# ... (rest of your blueprint imports)
from config import Config
from models import db, User 
from werkzeug.utils import secure_filename 

# Import ALL Blueprints (This is the critical step for code discovery)
from modules.auth.routes import auth_bp
from modules.jobseeker.routes import jobseeker_bp
from modules.employer.routes import employer_bp
from modules.admin.routes import admin_bp 

login_manager = LoginManager()
login_manager.login_view = 'auth.login'
login_manager.login_message_category = 'info'

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Ensure UPLOAD_FOLDER exists (assuming config.py defines it or setting a default)
    if 'UPLOAD_FOLDER' in app.config:
        os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True) 
    else:
        app.config['UPLOAD_FOLDER'] = os.path.join(os.getcwd(), 'uploads')


    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)

    # Register ALL Blueprints
    app.register_blueprint(auth_bp, url_prefix='/auth')
    app.register_blueprint(jobseeker_bp)
    app.register_blueprint(employer_bp)
    app.register_blueprint(admin_bp) 

    with app.app_context():
        # CRITICAL FIX: Explicitly import all model classes here to ensure schema discovery.
        from models import JobSeekerProfile, EmployerProfile, Job, Application, Notification
        
        db.create_all() 

        # OPTIONAL: Create a default admin user 
        if not User.query.filter_by(role='admin').first():
            admin = User(username='admin', email='admin@quickhire.com', role='admin')
            admin.set_password('Admin!123')
            db.session.add(admin)
            db.session.commit()
            print("Default admin user created: admin/Admin!123")

    @app.route('/')
    def index():
        # 1. If already logged in, skip the splash screen
        if current_user.is_authenticated:
            return redirect(url_for('auth.dashboard_redirect'))
            
        # 2. If not logged in, render the splash screen.
        return render_template('splash.html')

    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True)