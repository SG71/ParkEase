from flask import Blueprint, session, redirect, url_for, flash

logout_bp = Blueprint('signout' , __name__)

@logout_bp.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('home.index'))  
