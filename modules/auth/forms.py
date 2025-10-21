# modules/auth/forms.py
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, SelectField
from wtforms.validators import DataRequired, Email, EqualTo, ValidationError, Length
from models import User
import re

# ===============================================
# Custom Password Strength Validator Function
# ===============================================
def validate_password_strength(form, field):
    """Enforces real-world password requirements."""
    password = field.data
    
    if len(password) < 8:
        raise ValidationError('Password must be at least 8 characters long.')
    if not re.search(r'[A-Z]', password):
        raise ValidationError('Password must include at least one uppercase letter.')
    if not re.search(r'[a-z]', password):
        raise ValidationError('Password must include at least one lowercase letter.')
    if not re.search(r'[0-9]', password):
        raise ValidationError('Password must include at least one number.')
    if not re.search(r'[^A-Za-z0-9]', password):
        raise ValidationError('Password must include at least one special character (e.g., !, @, #, $).')


# ===============================================
# Job Seeker Registration Form 
# ===============================================
class JobSeekerRegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4, max=25)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), validate_password_strength])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    
    full_name = StringField('Full Name', validators=[DataRequired()])
    phone_number = StringField('Phone Number', validators=[DataRequired(), Length(max=20)])
    
    highest_education = SelectField('Highest Education', choices=[
        ('', 'Select Education Level'), 
        ('High School', 'High School'), 
        ('Associates', 'Associates'),
        ('Bachelors', 'Bachelors'),
        ('Masters', 'Masters'),
        ('PhD', 'PhD')
    ], validators=[DataRequired()])
    
    experience_level = SelectField('Experience Level', choices=[
        ('', 'Select Experience Level'), 
        ('Fresher', 'Fresher (0 years)'), 
        ('Entry', 'Entry-Level (1-2 yrs)'),
        ('Mid', 'Mid-Level (3-5 yrs)'),
        ('Senior', 'Senior-Level (6+ yrs)')
    ], validators=[DataRequired()])
    
    submit = SubmitField('Register as Job Seeker')

    def validate_username(self, username):
        if User.query.filter_by(username=username.data).first():
            raise ValidationError('That username is taken.')


# ===============================================
# Employer Registration Form 
# ===============================================
class EmployerRegistrationForm(FlaskForm):
    username = StringField('Username (Recruiter Login)', validators=[DataRequired(), Length(min=4, max=25)])
    email = StringField('Email (Business Contact)', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), validate_password_strength])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    
    recruiter_name = StringField('Your Full Name', validators=[DataRequired()])
    company_name = StringField('Company Name', validators=[DataRequired()])
    
    company_industry = SelectField('Industry Sector', choices=[
        ('', 'Select Industry'),
        ('Tech/Software', 'Tech/Software'), 
        ('Finance/Banking', 'Finance/Banking'),
        ('Healthcare', 'Healthcare'),
        ('Manufacturing', 'Manufacturing'),
        ('Retail/E-commerce', 'Retail/E-commerce'),
        ('Other', 'Other')
    ], validators=[DataRequired()])

    company_size = SelectField('Company Size (Employees)', choices=[
        ('', 'Select Company Size'),
        ('1-50', 'Small (1-50)'), 
        ('51-200', 'Medium (51-200)'),
        ('201-1000', 'Large (201-1000)'),
        ('1000+', 'Enterprise (1000+)')
    ], validators=[DataRequired()])
    
    submit = SubmitField('Register as Employer')

    def validate_username(self, username):
        if User.query.filter_by(username=username.data).first():
            raise ValidationError('That username is taken.')

# ===============================================
# Login Form 
# ===============================================
class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')