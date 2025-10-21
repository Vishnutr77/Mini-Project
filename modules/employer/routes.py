# modules/employer/routes.py (COMPLETE AND CORRECTED)
from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user

from models import db, Job, EmployerProfile, Application, Notification, User, JobSeekerProfile
from modules.employer.forms import JobPostForm
from datetime import datetime

employer_bp = Blueprint('employer', __name__, url_prefix='/employer', template_folder='templates')

def is_employer():
    """Helper function to ensure only employers access these routes."""
    return current_user.is_authenticated and current_user.role == 'employer'

# -------------------------------------------------------------------
# 1. EMPLOYER DASHBOARD ROUTE
# -------------------------------------------------------------------
@employer_bp.route('/dashboard')
@login_required
def dashboard():
    if not is_employer():
        flash('Access denied.', 'danger')
        return redirect(url_for('auth.dashboard_redirect'))

    profile = EmployerProfile.query.filter_by(user_id=current_user.id).first()
    
    if not profile:
        flash('Employer profile missing. Please contact administration.', 'danger')
        return redirect(url_for('auth.logout'))

    jobs = profile.jobs.all()
    return render_template('employer/dashboard.html', title='Employer Dashboard', jobs=jobs)

# -------------------------------------------------------------------
# 2. POST JOB ROUTE
# -------------------------------------------------------------------
@employer_bp.route('/post_job', methods=['GET', 'POST'])
@login_required
def post_job():
    if not is_employer():
        flash('Access denied.', 'danger')
        return redirect(url_for('auth.dashboard_redirect'))
        
    form = JobPostForm()
    profile = EmployerProfile.query.filter_by(user_id=current_user.id).first()
    
    if form.validate_on_submit():
        job = Job(
            employer_id=profile.id,
            title=form.title.data,
            description=form.description.data,
            salary=form.salary.data,
            location=form.location.data,
        )
        db.session.add(job)
        db.session.commit()
        flash('Job posted successfully!', 'success')
        return redirect(url_for('employer.dashboard'))
        
    return render_template('employer/post_job.html', title='Post New Job', form=form)

# -------------------------------------------------------------------
# 3. EDIT JOB ROUTE
# -------------------------------------------------------------------
@employer_bp.route('/edit_job/<int:job_id>', methods=['GET', 'POST'])
@login_required
def edit_job(job_id):
    if not is_employer():
        flash('Access denied.', 'danger')
        return redirect(url_for('auth.dashboard_redirect'))
    
    job = Job.query.get_or_404(job_id)
    profile = EmployerProfile.query.filter_by(user_id=current_user.id).first()

    if job.employer_id != profile.id:
        flash('Unauthorized access: You do not own this job posting.', 'danger')
        return redirect(url_for('employer.dashboard'))
        
    form = JobPostForm()

    if form.validate_on_submit():
        job.title = form.title.data
        job.description = form.description.data
        job.salary = form.salary.data
        job.location = form.location.data
        
        db.session.commit()
        flash('Job posting updated successfully!', 'success')
        return redirect(url_for('employer.dashboard'))

    elif request.method == 'GET':
        form.title.data = job.title
        form.description.data = job.description
        form.salary.data = job.salary
        form.location.data = job.location
    
    return render_template('employer/post_job.html', title='Edit Job Post', form=form, job=job)

# -------------------------------------------------------------------
# 4. VIEW APPLICANTS ROUTE
# -------------------------------------------------------------------
@employer_bp.route('/applicants/<int:job_id>')
@login_required
def view_applicants(job_id):
    if not is_employer():
        flash('Access denied.', 'danger')
        return redirect(url_for('auth.dashboard_redirect'))

    job = Job.query.get_or_404(job_id)
    profile = EmployerProfile.query.filter_by(user_id=current_user.id).first()
    
    if job.employer_id != profile.id:
        flash('Access denied: Job does not belong to your company.', 'danger')
        return redirect(url_for('employer.dashboard'))
        
    applicants = Application.query.filter_by(job_id=job_id).order_by(Application.match_score.desc()).all()
    
    applicants_data = []
    for app in applicants:
        seeker_profile = JobSeekerProfile.query.get(app.jobseeker_profile_id)
        seeker_user = seeker_profile.user
        
        applicants_data.append({
            'application': app,
            'user': seeker_user,
            'match_score': f"{app.match_score:.2f}%",
            'status': app.status
        })

    return render_template('employer/applicants.html', title=f'Applicants for {job.title}', job=job, applicants=applicants_data)

# -------------------------------------------------------------------
# 5. ACCEPT APPLICANT ROUTE
# -------------------------------------------------------------------
@employer_bp.route('/accept_applicant/<int:application_id>', methods=['POST'])
@login_required
def accept_applicant(application_id):
    if not is_employer():
        flash('Access denied.', 'danger')
        return redirect(url_for('auth.dashboard_redirect'))

    application = Application.query.get_or_404(application_id)
    job = application.job
    profile = EmployerProfile.query.filter_by(user_id=current_user.id).first()

    if job.employer_id != profile.id:
        flash('Unauthorized action.', 'danger')
        return redirect(url_for('employer.dashboard'))
        
    if application.status == 'Accepted':
        flash('Candidate has already been accepted for this position.', 'warning')
        return redirect(request.referrer)

    application.status = 'Accepted'
    
    jobseeker_user_id = application.jobseeker.user.id
    company_name = job.employer.company_name if job.employer.company_name else "Your Employer"

    notification_message = (
        f"🎉 Congratulations! Your application for the position of {job.title} "
        f"at {company_name} has been accepted. Please check your email for "
        f"next steps regarding your interview or offer details."
    )
    
    notification = Notification(
        user_id=jobseeker_user_id,
        message=notification_message,
        timestamp=datetime.utcnow()
    )
    
    db.session.add(notification)
    db.session.commit()
    
    flash(f'Candidate {application.jobseeker.user.username} successfully accepted. Notification sent.', 'success')
    return redirect(request.referrer or url_for('employer.dashboard'))