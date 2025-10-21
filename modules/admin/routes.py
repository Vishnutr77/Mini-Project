# modules/admin/routes.py (COMPLETE CODE)
from flask import Blueprint, render_template, redirect, url_for, flash
from flask_login import login_required, current_user
from models import db, User, Job, JobSeekerProfile, EmployerProfile, Application # Import ALL Models!

# -------------------- CRITICAL FIX: DEFINE THE BLUEPRINT! --------------------
admin_bp = Blueprint('admin', __name__, url_prefix='/admin', template_folder='templates')
# -----------------------------------------------------------------------------

def is_admin():
    """Helper function to ensure only admins access these routes."""
    return current_user.is_authenticated and current_user.role == 'admin'

@admin_bp.route('/dashboard')
@login_required
def dashboard():
    if not is_admin():
        flash('Access denied.', 'danger')
        return redirect(url_for('auth.dashboard_redirect'))
    
    # Fetch counts for the dashboard
    jobseeker_count = User.query.filter_by(role='jobseeker').count()
    employer_count = User.query.filter_by(role='employer').count()
    job_count = Job.query.count()

    return render_template('admin/dashboard.html', 
        title='Admin Dashboard', 
        jobseeker_count=jobseeker_count,
        employer_count=employer_count,
        job_count=job_count
    )

@admin_bp.route('/manage_users')
@login_required
def manage_users():
    if not is_admin():
        flash('Access denied.', 'danger')
        return redirect(url_for('auth.dashboard_redirect'))
    
    # Fetch all job seekers and employers
    jobseekers = User.query.filter_by(role='jobseeker').all()
    employers = User.query.filter_by(role='employer').all()
    
    return render_template('admin/manage_users.html', 
                           title='Manage Users', 
                           jobseekers=jobseekers, 
                           employers=employers)

@admin_bp.route('/delete_user/<int:user_id>', methods=['POST'])
@login_required
def delete_user(user_id):
    if not is_admin():
        flash('Access denied.', 'danger')
        return redirect(url_for('admin.manage_users'))

    user_to_delete = db.session.get(User, user_id)
    if not user_to_delete or user_to_delete.role == 'admin':
        flash('Cannot delete this user or user not found.', 'danger')
        return redirect(url_for('admin.manage_users'))

    username = user_to_delete.username
    role = user_to_delete.role
    
    try:
        # Delete related data before deleting the main user/profile
        if role == 'jobseeker':
            profile = JobSeekerProfile.query.filter_by(user_id=user_id).first()
            if profile:
                Application.query.filter_by(jobseeker_profile_id=profile.id).delete()
                db.session.delete(profile)
                
        elif role == 'employer':
            profile = EmployerProfile.query.filter_by(user_id=user_id).first()
            if profile:
                Job.query.filter_by(employer_id=profile.id).delete()
                db.session.delete(profile)
                
        # Finally, delete the User record
        db.session.delete(user_to_delete)
        db.session.commit()
        flash(f'Successfully deleted {role.capitalize()} profile for "{username}".', 'success')
        
    except Exception as e:
        db.session.rollback()
        flash(f'Error deleting user: {e}', 'danger')

    return redirect(url_for('admin.manage_users'))