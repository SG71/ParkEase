from flask import Blueprint, render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash
from sqlalchemy.exc import IntegrityError, OperationalError
from models import db, User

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
            flash("Password length must be less than 15 characters.")
            return redirect(url_for("registration"))

        hashed_password = generate_password_hash(password)

        try:
            user = User(
                name=name,
                email=email,
                password=hashed_password, 
                phone_no=phone_no,
                address=address,
                pincode=pincode,
                state=state,
                city=city
            )
            db.session.add(user)
            db.session.commit()

            session['user_id'] = user.id
            
            return redirect(url_for('user.userdashboard'))

        except (IntegrityError, OperationalError) as e:
            db.session.rollback()
            error_str = str(e.orig)

            if "Invalid phone no" in error_str:
                flash("Phone number must be exactly 10 digits.", "danger")
            elif "Number is already in use" in error_str:
                flash("This phone number is already registered.", "danger")
            elif "Email is already in use" in error_str:
                flash("This email is already registered.", "danger")
            else:
                flash("Registration failed. Please try again.", "danger")

    return render_template('register/registration.html')

