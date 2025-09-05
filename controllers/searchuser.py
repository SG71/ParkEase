from flask import Blueprint, render_template, request, flash
import sqlite3
from datetime import datetime
from collections import defaultdict

search_user_bp = Blueprint('search', __name__)

@search_user_bp.route('/search', methods=['GET', 'POST'])  
def searchuser():
    user = None
    arcbookings = defaultdict(list)
    actbookings = []

    if request.method == 'POST':
        user_id = request.form['user_id'].strip()

        if not user_id.isdigit():
            flash("User ID is required", "warning")
            return render_template('dashboard/admindashboard.html' , user=None)

        with sqlite3.connect('database.db') as conn:
            conn.row_factory = sqlite3.Row
            c = conn.cursor()

            c.execute("SELECT * FROM users WHERE id = ?", (user_id,))
            user = c.fetchone()

            if not user:
                return render_template('search/searchuser.html')

            c.execute("""
                SELECT lot_id, spot_id, parking_timestamp, leaving_timestamp, parking_cost_per_unit_time
                FROM parking_booking_archive
                WHERE user_id = ?
                ORDER BY parking_timestamp DESC
            """, (user_id,))
            arcrows = c.fetchall()

            for row in arcrows:
                entry = datetime.strptime(row['parking_timestamp'], "%Y-%m-%d %H:%M:%S")
                exit = datetime.strptime(row['leaving_timestamp'], "%Y-%m-%d %H:%M:%S")
                duration = round((exit - entry).total_seconds() / 3600, 2)
                row = dict(row)
                cost = round(duration * row['parking_cost_per_unit_time'], 2)
                row['duration_hours'] = duration
                row['cost'] = cost

                arcbookings['data'].append(row)

            c.execute("""
                SELECT lot_id, spot_id, parking_timestamp, parking_cost_per_unit_time
                FROM reserve_parking_spot
                WHERE user_id = ?
                ORDER BY parking_timestamp DESC
            """, (user_id,))
            actbookings = [dict(row) for row in c.fetchall()]

    return render_template('search/searchuser.html', user=user, arcbookings=arcbookings, actbookings=actbookings)
