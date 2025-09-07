from flask import Blueprint, render_template, request, session, redirect, url_for, flash
from werkzeug.security import check_password_hash
from models import User, Admin

user_login_bp = Blueprint('userlogin', __name__)
admin_login_bp = Blueprint('adminlogin', __name__)

@user_login_bp.route('/login', methods=['GET', 'POST'])
def user_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        user = User.query.filter_by(email = email).first()

        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            return redirect(url_for('user.userdashboard'))  
        else:
            flash("Incorrect email or password. Please try again.", "danger")

    return render_template('admin_and_user_login/login.html')

@admin_login_bp.route('/adminlogin', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        admin = Admin.query.filter_by(username = username).first()

        if admin:
            session['admin'] = admin.username
            return redirect(url_for('admin.admindashboard'))  
        else:
            flash("Incorrect username or password. Please try again.", "danger")

    return render_template('admin_and_user_login/adminlogin.html')
