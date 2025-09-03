from flask import Blueprint, render_template
import sqlite3

view_user_bp = Blueprint('view_user', __name__)

@view_user_bp.route('/admindashboard/userdetails')
def userdetails():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row  
    c = conn.cursor()

    c.execute("SELECT * FROM users")
    users = c.fetchall()

    conn.close()
    return render_template('viewusers/viewusers.html', users=users)