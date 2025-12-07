from flask import Blueprint, render_template, request, flash
from flask_login import login_required, current_user
from .models import Course
from . import db

views = Blueprint('views', __name__)

@views.route('/', methods=['GET', 'POST'])
@login_required
def home():
    if request.method == 'POST':
        course1 = request.form.get('course1')
        course2 = request.form.get('course2')
        course3 = request.form.get('course3')

        # Save each non-empty course
        for course_name in [course1, course2, course3]:
            if course_name and len(course_name.strip()) > 0:
                new_course = Course(name=course_name.strip(), user_id=current_user.id)
                db.session.add(new_course)

        db.session.commit()
        flash('Courses registered successfully!', category='success')

    return render_template("home.html", user=current_user)