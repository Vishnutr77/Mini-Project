# modules/jobseeker/routes.py
from flask import Blueprint, render_template, redirect, url_for, flash, current_app, request
from flask_login import login_required, current_user
import os
import json
import io 

# --- CRITICAL FIX: Correctly import all models and forms ---
# Ensure Notification is imported for the dashboard to compile
from models import db, Job, Application, JobSeekerProfile, Notification 
from modules.jobseeker.forms import ResumeUploadForm, JobSeekerProfileEditForm 
from utils.nlp_core import extract_text_from_file, extract_skills, calculate_match_score
# -----------------------------------------------------------

# -------------------- DEFINE THE BLUEPRINT! -------------------------
jobseeker_bp = Blueprint('jobseeker', __name__, url_prefix='/seeker', template_folder='templates')
# --------------------------------------------------------------------

def is_jobseeker():
    """Helper function to ensure only jobseekers access these routes."""
    return current_user.is_authenticated and current_user.role == 'jobseeker'

# -------------------------------------------------------------------
# 1. DASHBOARD ROUTE (The missing endpoint fix)
# -------------------------------------------------------------------
@jobseeker_bp.route('/dashboard') # <--- CORRECT ROUTE DEFINITION
@login_required
def dashboard():
    if not is_jobseeker():
        flash('Access denied.', 'danger')
        return redirect(url_for('auth.dashboard_redirect'))
    
    jobs = Job.query.all()
    profile = JobSeekerProfile.query.filter_by(user_id=current_user.id).first()
    
    applications = []
    notifications = [] 
    
    if profile:
        applications = Application.query.filter_by(jobseeker_profile_id=profile.id).all()
        # Fetch notifications to display professional acceptance message
        notifications = Notification.query.filter_by(user_id=current_user.id, is_read=False).order_by(Notification.timestamp.desc()).all()


    return render_template('jobseeker/dashboard.html', 
                           title='Job Seeker Dashboard', 
                           jobs=jobs, 
                           applications=applications,
                           notifications=notifications)

# -------------------------------------------------------------------
# 2. UPLOAD RESUME ROUTE
# -------------------------------------------------------------------
@jobseeker_bp.route('/upload_resume', methods=['GET', 'POST'])
@login_required
def upload_resume():
    if not is_jobseeker():
        flash('Access denied.', 'danger')
        return redirect(url_for('auth.dashboard_redirect'))
    
    form = ResumeUploadForm()
    profile = JobSeekerProfile.query.filter_by(user_id=current_user.id).first()
    
    if not profile:
        flash('Your profile record is missing. Please contact admin.', 'danger')
        return redirect(url_for('jobseeker.dashboard'))

    if form.validate_on_submit():
        f = form.resume.data
        filename = f.filename
        
        file_stream = io.BytesIO(f.read())
        f.seek(0)
        
        resume_text = extract_text_from_file(file_stream, filename)
        extracted_skills = extract_skills(resume_text)
        
        profile.resume_text = resume_text 
        profile.skills_json = json.dumps(extracted_skills)
        
        db.session.commit()
        flash('Resume analyzed and profile updated successfully!', 'success')
        return redirect(url_for('jobseeker.dashboard'))

    return render_template('jobseeker/upload_resume.html', title='Upload Resume', form=form, profile=profile)

# -------------------------------------------------------------------
# 3. APPLY JOB ROUTE (Includes 30% Eligibility Check)
# -------------------------------------------------------------------
@jobseeker_bp.route('/apply/<int:job_id>', methods=['POST'])
@login_required
def apply(job_id):
    if not is_jobseeker():
        flash('Access denied.', 'danger')
        return redirect(url_for('auth.dashboard_redirect'))

    job = Job.query.get_or_404(job_id)
    profile = JobSeekerProfile.query.filter_by(user_id=current_user.id).first()

    if not profile or not profile.resume_text:
        flash('Please upload and analyze your resume first to check eligibility!', 'warning')
        return redirect(url_for('jobseeker.upload_resume'))

    existing_application = Application.query.filter_by(
        jobseeker_profile_id=profile.id, 
        job_id=job.id
    ).first()
    
    if existing_application:
        flash(f'You have already applied for {job.title}. Status: {existing_application.status}.', 'info')
        return redirect(url_for('jobseeker.dashboard')) 

    resume_text = profile.resume_text
    job_description = job.description
    match_score = calculate_match_score(resume_text, job_description)

    ELIGIBILITY_THRESHOLD = 30.0 
    
    if match_score < ELIGIBILITY_THRESHOLD:
        flash(f'Eligibility Check Failed (Score: {match_score:.2f}%): You are **NOT ELIGIBLE** for the post "{job.title}". Score is below {ELIGIBILITY_THRESHOLD}%.', 'danger')
        status = 'Ineligible' 
    else:
        flash(f'Eligibility Check Passed (Score: {match_score:.2f}%): You are **ELIGIBLE** for the post "{job.title}"! Application submitted.', 'success')
        status = 'Applied'

    application = Application(
        jobseeker_profile_id=profile.id,
        job_id=job.id,
        match_score=match_score,
        status=status
    )
    db.session.add(application)
    db.session.commit()
    
    return redirect(url_for('jobseeker.dashboard'))


# -------------------------------------------------------------------
# 4. EDIT PROFILE ROUTE
# -------------------------------------------------------------------
@jobseeker_bp.route('/edit_profile', methods=['GET', 'POST'])
@login_required
def edit_profile():
    if not is_jobseeker():
        flash('Access denied.', 'danger')
        return redirect(url_for('auth.dashboard_redirect'))
        
    profile = JobSeekerProfile.query.filter_by(user_id=current_user.id).first()
    
    if not profile:
        flash('Profile data not found. Please contact admin.', 'danger')
        return redirect(url_for('jobseeker.dashboard'))

    form = JobSeekerProfileEditForm() 

    if form.validate_on_submit():
        profile.full_name = form.full_name.data
        profile.phone_number = form.phone_number.data
        profile.highest_education = form.highest_education.data
        profile.experience_level = form.experience_level.data
        
        db.session.commit()
        flash('Your profile details have been updated successfully!', 'success')
        return redirect(url_for('jobseeker.dashboard'))

    elif request.method == 'GET':
        form.full_name.data = profile.full_name
        form.phone_number.data = profile.phone_number
        form.highest_education.data = profile.highest_education
        form.experience_level.data = profile.experience_level

    return render_template('jobseeker/edit_profile.html', title='Edit Profile', form=form)