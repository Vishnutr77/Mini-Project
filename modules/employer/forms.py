# modules/employer/forms.py (CORRECTED)

from flask_wtf import FlaskForm # <--- YOU MUST ADD THIS ONE
from wtforms import StringField, TextAreaField, SubmitField # <--- AND MAKE SURE SubmitField IS HERE
from wtforms.validators import DataRequired

class JobPostForm(FlaskForm): # This form must also be defined here if used by routes
    title = StringField('Job Title', validators=[DataRequired()])
    description = TextAreaField('Job Description (Include requirements/skills)', validators=[DataRequired()])
    salary = StringField('Salary Range (e.g., 50k - 70k)')
    location = StringField('Location')
    submit = SubmitField('Post Job')


class CompanyProfileForm(FlaskForm):
    company_name = StringField('Company Name', validators=[DataRequired()])
    industry = StringField('Industry')
    description = TextAreaField('Company Description')
    # Add logo upload field later
    submit = SubmitField('Update Company Profile')