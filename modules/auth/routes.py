from flask import Blueprint, render_template, redirect, url_for, flash, request
from flask_login import login_user, current_user, logout_user, login_required
from modules.auth.forms import JobSeekerRegistrationForm, EmployerRegistrationForm, LoginForm
from models import db, User, JobSeekerProfile, EmployerProfile, Notification 
from datetime import datetime

# -------------------- DEFINE THE BLUEPRINT! -------------------------
auth_bp = Blueprint('auth', __name__, template_folder='templates')
# --------------------------------------------------------------------

# -------------------------------------------------------------------
# 1. REGISTRATION CHOICE ROUTE (auth.register_choice)
# -------------------------------------------------------------------
@auth_bp.route('/register', methods=['GET'])
def register_choice():
    """Route that renders the initial page to select user type."""
    if current_user.is_authenticated:
        return redirect(url_for('auth.dashboard_redirect')) 
    return render_template('register_choice.html', title='Register')


# -------------------------------------------------------------------
# 2. JOB SEEKER REGISTRATION ROUTE (auth.register_jobseeker)
# -------------------------------------------------------------------
@auth_bp.route('/register/jobseeker', methods=['GET', 'POST'])
def register_jobseeker():
    if current_user.is_authenticated:
        return redirect(url_for('auth.dashboard_redirect'))

    form = JobSeekerRegistrationForm()
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data, role='jobseeker')
        user.set_password(form.password.data)
        
        db.session.add(user)
        try:
            db.session.flush() 
        except Exception:
            db.session.rollback()
            flash('Registration failed. Username or email may already be taken.', 'danger')
            return render_template('register_jobseeker.html', title='Job Seeker Registration', form=form)

        profile = JobSeekerProfile(
            user_id=user.id,
            full_name=form.full_name.data,
            phone_number=form.phone_number.data,
            highest_education=form.highest_education.data,
            experience_level=form.experience_level.data
        )
        db.session.add(profile)
        db.session.commit()
        
        flash(f'Job Seeker account created! Please log in.', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('register_jobseeker.html', title='Job Seeker Registration', form=form)


# -------------------------------------------------------------------
# 3. EMPLOYER REGISTRATION ROUTE (auth.register_employer)
# -------------------------------------------------------------------
@auth_bp.route('/register/employer', methods=['GET', 'POST'])
def register_employer():
    if current_user.is_authenticated:
        return redirect(url_for('auth.dashboard_redirect'))

    form = EmployerRegistrationForm() 
    
    if form.validate_on_submit():
        user = User(username=form.username.data, email=form.email.data, role='employer')
        user.set_password(form.password.data)
        
        db.session.add(user)
        try:
            db.session.flush() 
        except Exception:
            db.session.rollback()
            flash('Registration failed. Username or email may already be taken.', 'danger')
            return render_template('register_employer.html', title='Employer Registration', form=form)
        
        profile = EmployerProfile(
            user_id=user.id,
            recruiter_name=form.recruiter_name.data,
            company_name=form.company_name.data,
            company_industry=form.company_industry.data,
            company_size=form.company_size.data
        )
        db.session.add(profile)
        db.session.commit()
        
        flash(f'Employer account for {form.company_name.data} created! Please log in.', 'success')
        return redirect(url_for('auth.login'))
        
    return render_template('register_employer.html', title='Employer Registration', form=form)


# -------------------------------------------------------------------
# 4. LOGIN ROUTE (auth.login)
# -------------------------------------------------------------------
@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('auth.dashboard_redirect'))

    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data).first()
        if user and user.check_password(form.password.data):
            login_user(user)
            flash('Login successful!', 'success')
            return redirect(url_for('auth.dashboard_redirect')) 
        else:
            flash('Login Unsuccessful. Check username and password', 'danger')

    return render_template('login.html', title='Login', form=form)


# -------------------------------------------------------------------
# 5. LOGOUT ROUTE (auth.logout)
# -------------------------------------------------------------------
@auth_bp.route('/logout')
@login_required
def logout():
    logout_user()
    flash('You have been logged out.', 'info')
    return redirect(url_for('auth.login'))


# -------------------------------------------------------------------
# 6. ROLE REDIRECTION ROUTE (auth.dashboard_redirect) - CRITICAL FIX
# -------------------------------------------------------------------
@auth_bp.route('/dashboard-redirect')
@login_required
def dashboard_redirect():
    """Directs logged-in users to their appropriate dashboard based on role."""
    
    # This structure guarantees a return statement is hit in all cases.
    
    if current_user.role == 'admin':
        # This redirect requires the 'admin.dashboard' endpoint to be available.
        return redirect(url_for('admin.dashboard'))
    elif current_user.role == 'jobseeker':
        # This redirect requires the 'jobseeker.dashboard' endpoint to be available.
        return redirect(url_for('jobseeker.dashboard')) 
    elif current_user.role == 'employer':
        # This redirect requires the 'employer.dashboard' endpoint to be available.
        return redirect(url_for('employer.dashboard')) 
    else:
        # Final safety fallback for an invalid/missing role.
        flash('User role is undefined or invalid. Logging out for safety.', 'warning')
        return redirect(url_for('auth.logout'))