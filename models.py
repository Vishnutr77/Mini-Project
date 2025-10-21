# models.py
from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import json

db = SQLAlchemy()

# ----------------- Core User Models -----------------

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(128))
    role = db.Column(db.String(20), default='jobseeker') 

    jobseeker_profile = db.relationship('JobSeekerProfile', backref='user', uselist=False)
    employer_profile = db.relationship('EmployerProfile', backref='user', uselist=False)

    def set_password(self, password):
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        return check_password_hash(self.password_hash, password)

    def __repr__(self):
        return f"User('{self.username}', '{self.role}')"

# ----------------- Profile Models -----------------

class JobSeekerProfile(db.Model):
    __tablename__ = 'job_seeker_profile' # CRITICAL FIX: Ensures consistent table name
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False)
    
    # Registration Fields
    full_name = db.Column(db.String(100), nullable=True)
    phone_number = db.Column(db.String(20))
    highest_education = db.Column(db.String(50))
    experience_level = db.Column(db.String(50))
    
    # NLP Data Fields
    skills_json = db.Column(db.Text)
    resume_text = db.Column(db.Text) 
    resume_path = db.Column(db.String(255))
    
    
class EmployerProfile(db.Model):
    __tablename__ = 'employer_profile'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), unique=True, nullable=False)
    
    # Registration Fields
    recruiter_name = db.Column(db.String(100))
    company_name = db.Column(db.String(100), nullable=False)
    company_industry = db.Column(db.String(100))
    company_size = db.Column(db.String(50))
    
    jobs = db.relationship('Job', backref='employer', lazy='dynamic')

# ----------------- Project Models -----------------

class Job(db.Model):
    __tablename__ = 'job'
    
    id = db.Column(db.Integer, primary_key=True)
    employer_id = db.Column(db.Integer, db.ForeignKey('employer_profile.id'), nullable=False)
    title = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=False)
    salary = db.Column(db.String(50))
    location = db.Column(db.String(100))
    
    applications = db.relationship('Application', backref='job', lazy='dynamic')
    
class Application(db.Model):
    __tablename__ = 'application'
    
    id = db.Column(db.Integer, primary_key=True)
    # CRITICAL FIX: Foreign Key matches explicit table name 'job_seeker_profile'
    jobseeker_profile_id = db.Column(db.Integer, db.ForeignKey('job_seeker_profile.id'), nullable=False)
    job_id = db.Column(db.Integer, db.ForeignKey('job.id'), nullable=False)
    
    match_score = db.Column(db.Float, default=0.0)
    status = db.Column(db.String(20), default='Applied')
    
    jobseeker = db.relationship('JobSeekerProfile', backref='applications', foreign_keys=[jobseeker_profile_id])

class Notification(db.Model):
    __tablename__ = 'notification'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    message = db.Column(db.String(500), nullable=False)
    is_read = db.Column(db.Boolean, default=False)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)