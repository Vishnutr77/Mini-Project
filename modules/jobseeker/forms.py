# modules/jobseeker/forms.py
from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileAllowed, FileRequired
from wtforms import StringField, SelectField, SubmitField
from wtforms.validators import DataRequired, Length

# --- 1. Resume Upload Form ---
class ResumeUploadForm(FlaskForm):
    resume = FileField('Upload Resume (PDF/DOCX)', validators=[
        FileRequired(),
        FileAllowed(['pdf', 'docx'], 'PDF and DOCX files only!')
    ])
    submit = SubmitField('Analyze & Upload')

# --- 2. Profile Edit Form ---
class JobSeekerProfileEditForm(FlaskForm):
    full_name = StringField('Full Name', validators=[DataRequired()])
    phone_number = StringField('Phone Number', validators=[DataRequired(), Length(max=20)])
    
    highest_education = SelectField('Highest Education', choices=[
        ('High School', 'High School'), 
        ('Associates', 'Associates'),
        ('Bachelors', 'Bachelors'),
        ('Masters', 'Masters'),
        ('PhD', 'PhD')
    ], validators=[DataRequired()])
    
    experience_level = SelectField('Experience Level', choices=[
        ('Fresher', 'Fresher (0 years)'), 
        ('Entry', 'Entry-Level (1-2 yrs)'),
        ('Mid', 'Mid-Level (3-5 yrs)'),
        ('Senior', 'Senior-Level (6+ yrs)')
    ], validators=[DataRequired()])

    submit = SubmitField('Update Profile')