import os
from datetime import datetime
from flask import Flask, render_template, redirect, url_for, flash, request, abort
from flask_login import LoginManager, login_user, login_required, logout_user, current_user
from models import db, User, PickupRequest
from forms import RegistrationForm, LoginForm, RequestPickupForm, SettingsForm, DeleteAccountForm, EmptyForm

# --- App Factory ---
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('SECRET_KEY', 'change-me-taka-ni-pesa-12345')
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///taka_ni_pesa.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Init DB & Login
db.init_app(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

@login_manager.user_loader
def load_user(user_id):
    return db.session.get(User, int(user_id))

# Create tables + seed admin on first run
with app.app_context():
    db.create_all()
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@example.com',
            phone='0000000000',
            role='admin'
        )
        admin.set_password('qwertyuiop')
        db.session.add(admin)
        db.session.commit()

# --- Helpers ---
from functools import wraps

def admin_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            abort(403)
        return f(*args, **kwargs)
    return wrapper

# --- Routes ---
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    form = RegistrationForm()
    if form.validate_on_submit():
        user = User(
            username=form.username.data.strip(),
            email=form.email.data.lower().strip(),
            phone=form.phone.data.strip(),
        )
        user.set_password(form.password.data)
        db.session.add(user)
        db.session.commit()
        flash('Account created! You can log in now.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html', form=form)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    form = LoginForm()
    if form.validate_on_submit():
        user = User.query.filter_by(username=form.username.data.strip()).first()
        if user and user.check_password(form.password.data):
            login_user(user, remember=form.remember.data)
            flash(f'Welcome back, {user.username}!', 'success')
            next_page = request.args.get('next')
            return redirect(next_page or url_for('dashboard'))
        else:
            flash('Invalid username or password.', 'danger')
    return render_template('login.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Logged out. See you soon!', 'info')
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def dashboard():
    my_requests = PickupRequest.query.filter_by(user_id=current_user.id).order_by(PickupRequest.created_at.desc()).all()
    return render_template('dashboard.html', my_requests=my_requests)

@app.route('/request-pickup', methods=['GET', 'POST'])
@login_required
def request_pickup():
    form = RequestPickupForm()
    if form.validate_on_submit():
        req = PickupRequest(
            user_id=current_user.id,
            address=form.address.data.strip(),
            pickup_date=form.pickup_date.data,
            time_slot=form.time_slot.data,
            waste_type=form.waste_type.data,
            notes=form.notes.data.strip() if form.notes.data else None,
            status='Pending'
        )
        db.session.add(req)
        db.session.commit()
        flash('Pickup requested! Admin will review shortly.', 'success')
        return redirect(url_for('dashboard'))
    return render_template('request_pickup.html', form=form)

@app.route('/settings', methods=['GET', 'POST'])
@login_required
def settings():
    sform = SettingsForm()
    dform = DeleteAccountForm()

    if sform.submit_save.data and sform.validate_on_submit():
        # Ensure email unique if changed
        existing = User.query.filter(User.email==sform.email.data.lower(), User.id!=current_user.id).first()
        if existing:
            flash('That email is already used by another account.', 'warning')
        else:
            current_user.email = sform.email.data.lower()
            current_user.phone = sform.phone.data
            db.session.commit()
            flash('Settings updated!', 'success')
            return redirect(url_for('settings'))

    if dform.submit_delete.data and dform.validate_on_submit():
        uid = current_user.id
        logout_user()
        user = db.session.get(User, uid)
        db.session.delete(user)
        db.session.commit()
        flash('Your account was deleted. We hope to see you again!', 'info')
        return redirect(url_for('index'))

    # Pre-fill current values
    if request.method == 'GET':
        sform.email.data = current_user.email
        sform.phone.data = current_user.phone

    return render_template('settings.html', sform=sform, dform=dform)

@app.route('/admin')
@login_required
@admin_required
def admin():
    total_users = User.query.count()
    total_requests = PickupRequest.query.count()
    pending = PickupRequest.query.filter_by(status='Pending').count()
    recent = PickupRequest.query.order_by(PickupRequest.created_at.desc()).limit(50).all()
    empty_form = EmptyForm()
    return render_template('admin.html', total_users=total_users, total_requests=total_requests,
                           pending=pending, recent=recent, empty_form=empty_form)

@app.route('/admin/update_status/<int:request_id>', methods=['POST'])
@login_required
@admin_required
def admin_update_status(request_id):
    allowed = {'Pending','Accepted','Completed','Rejected'}
    new_status = request.form.get('status')
    if new_status not in allowed:
        abort(400)
    req = db.session.get(PickupRequest, request_id)
    if not req:
        abort(404)
    req.status = new_status
    db.session.commit()
    flash(f'Request #{request_id} marked as {new_status}.', 'success')
    return redirect(url_for('admin'))

# --- Run ---
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
