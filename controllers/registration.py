from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash
import sqlite3

register_bp = Blueprint('signin', __name__)

@register_bp.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        phone_no = request.form['phone_no']
        state = request.form['state']
        city = request.form['city']
        address = request.form['address']
        pincode = request.form['pincode']

        if len(password) > 15:
            flash("Password must not exceed 15 characters.", "danger")
            return redirect(url_for('register'))

        hashed_password = generate_password_hash(password)

        try:
            conn = sqlite3.connect('database.db')
            c = conn.cursor()
            c.execute("""
                INSERT INTO users (name, email, password, phone_no, address, pincode, state, city)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (name, email, hashed_password, phone_no, address, pincode, state, city))

            user_id = c.lastrowid
            conn.commit()
            conn.close()

            flash("Registration successful! You are now logged in.", "success")
            session['user_id'] = user_id
            return redirect(url_for('user.userdashboard'))

        except sqlite3.IntegrityError as e:
            error_message = str(e)

            if "Invalid phone no" in error_message:
                flash("Phone number must be exactly 10 digits.", "danger")
            elif "Number is already in use" in error_message:
                flash("This phone number is already registered.", "danger")
            elif "Email is already in use" in error_message:
                flash("This email is already registered.", "danger")
            else:
                flash("Registration failed. Please try again.", "danger")

            return redirect(url_for('signin.register'))

    return render_template('register/registration.html')

