from flask import Blueprint, render_template, request, session, redirect, url_for, flash
from werkzeug.security import check_password_hash
import sqlite3

user_login_bp = Blueprint('userlogin', __name__)
admin_login_bp = Blueprint('adminlogin', __name__)

@user_login_bp.route('/login', methods=['GET', 'POST'])
def user_login():
    if request.method == 'POST':
        email = request.form['email']
        password = request.form['password']

        with sqlite3.connect('database.db') as conn:
            conn.row_factory = sqlite3.Row
            c = conn.cursor()
            c.execute("SELECT * FROM users WHERE email = ?", (email,))
            user = c.fetchone()

        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            flash("Login successful!", "success")
            return redirect(url_for('userdashboard'))  
        else:
            flash("Incorrect email or password. Please try again.", "danger")

    return render_template('admin_and_user_login/login.html')

@admin_login_bp.route('/adminlogin', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        with sqlite3.connect('database.db') as conn:
            conn.row_factory = sqlite3.Row
            c = conn.cursor()
            c.execute("SELECT * FROM admin WHERE username = ? AND password = ?", (username, password))
            admin = c.fetchone()

        if admin:
            session['admin'] = admin['username']
            flash("Admin login successful!", "success")
            return redirect(url_for('admin.admindashboard'))  
        else:
            flash("Incorrect username or password. Please try again.", "danger")

    return render_template('admin_and_user_login/adminlogin.html')
