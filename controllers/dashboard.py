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
    
    user_id = session.get('user_id')
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("""
        SELECT lot_id, spot_id, parking_timestamp, parking_cost_per_unit_time
        FROM reserve_parking_spot
        WHERE user_id = ? 
    """, (user_id,))
    
    rows = c.fetchall()
    columns = [desc[0] for desc in c.description]

    spot_data = [dict(zip(columns, row)) for row in rows]

    conn.close()

    return render_template('dashboard/userdashboard.html', user_id=user_id, spot_data=spot_data)
