from flask import Blueprint, flash, g, redirect, render_template, request, url_for, session
from werkzeug.security import generate_password_hash, check_password_hash
from urllib.parse import urlparse
from .models import User, Post

bp = Blueprint('auth', __name__, url_prefix='/auth')

@bp.before_app_request
def load_logged_in_user():
    user_id = session.get('user_id')

    if user_id is None:
        g.user = None
    else:
        g.user = User.query.get(user_id)

# Register
@bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        error = None

        if not email:
            error = 'Email is required.'
        elif not password:
            error = 'Password is required.'
        elif User.get_by_email(email):
            error = f"User {email} is already registered."

        if error is None:
            u = User(email=email)
            u.password = generate_password_hash(password)
            u.save()
            flash("Account created successfully. Please log in.")
            return redirect(url_for('auth.login'))

        flash(error)

    return render_template('auth/register.html')

@bp.route('/login', methods=('GET', 'POST'))
def login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']
        user = User.get_by_email(email)
        error = None

        if user is None:
            error = "Incorrect email."
        elif not check_password_hash(getattr(user, 'password', ''), password):
            error = "Incorrect password."

        if error is None:
            session.clear()
            session['user_id'] = user.id
            flash("Logged in successfully.")
            return redirect(url_for('index'))

        flash(error)

    return render_template('auth/login.html')

# Logout
@bp.route('/logout')
def logout():
    session.clear()
    flash("Logged out successfully.")
    return redirect(url_for('index'))