from flask import Blueprint, render_template, request, flash, redirect, url_for
from .models import User, Course  # 👈 import Course model
from werkzeug.security import generate_password_hash, check_password_hash
from . import db
from sqlalchemy import text
from flask_login import login_user, login_required, logout_user, current_user

auth = Blueprint('auth', __name__)

@auth.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')

        # ❌ VULNERABLE: Direct string concatenation
        query = f"SELECT * FROM user WHERE email = '{email}' AND password = '{password}'"
        print(f"Executing query: {query}")  # For demo visibility

        result = db.session.execute(text(query)).fetchone()

        if result:
            # Manually construct a User object from result
            user = User.query.get(result.id)
            login_user(user, remember=True)
            flash('Logged in successfully (vulnerable)!', category='success')
            return redirect(url_for('views.home'))
        else:
            flash('Invalid credentials.', category='error')

    return render_template("login.html", user=current_user)

@auth.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('auth.login'))

@auth.route('/sign-up', methods=['GET', 'POST'])
def sign_up():
    if request.method == 'POST':
        email = request.form.get('email')
        first_name = request.form.get('firstName')
        password1 = request.form.get('password1')
        password2 = request.form.get('password2')

        # 👇 Get course inputs from the form
        course1 = request.form.get('course1')
        course2 = request.form.get('course2')
        course3 = request.form.get('course3')

        user = User.query.filter_by(email=email).first()
        if user:
            flash('Email already exists.', category='error')
        elif len(email) < 4:
            flash('Email must be greater than 3 characters.', category='error')
        elif len(first_name) < 2:
            flash('First name must be greater than 1 character.', category='error')
        elif password1 != password2:
            flash('Passwords don\'t match.', category='error')
        elif len(password1) < 7:
            flash('Password must be at least 7 characters.', category='error')
        else:
            new_user = User(
                email=email,
                first_name=first_name,
                password=password1
            )
            db.session.add(new_user)
            db.session.commit()

            # 👇 Save the courses
            for course_name in [course1, course2, course3]:
                if course_name:
                    new_course = Course(name=course_name, user_id=new_user.id)
                    db.session.add(new_course)

            db.session.commit()

            login_user(new_user, remember=True)
            flash('Account created!', category='success')
            return redirect(url_for('views.home'))

    return render_template("sign_up.html", user=current_user)
