from flask import Blueprint, render_template, session, redirect, url_for, flash
import sqlite3

admindashboard_bp = Blueprint('admin' , __name__)
userdashboard_bp = Blueprint('user', __name__)

@admindashboard_bp.route('/admindashboard')
def admindashboard():
    if not session:
        flash("Please login" , "info")
        return redirect(url_for('adminlogin.admin_login'))
    
    return render_template('dashboard/admindashboard.html')

@userdashboard_bp.route('/userdashboard')
def userdashboard():
    if not session:
        flash("Please login", "info")
        return redirect(url_for('userlogin.user_login'))

    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row  
    c = conn.cursor()

    user_id = session.get('user_id')
    c.execute("""
        SELECT lot_id, spot_id, parking_timestamp, parking_cost_per_unit_time
        FROM reserve_parking_spot
        WHERE user_id = ? 
    """, (user_id,))
    
    spot_data = c.fetchall() 

    conn.close()

    return render_template('dashboard/userdashboard.html', spot_data=spot_data)
