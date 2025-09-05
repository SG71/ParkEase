from flask import Blueprint, render_template, session
import sqlite3
from datetime import datetime

user_history_bp = Blueprint('history', __name__)

@user_history_bp.route('/userdashboard/history')
def history():

    user_id = session.get('user_id')
    
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("""
        SELECT lot_id, spot_id, parking_timestamp, leaving_timestamp, parking_cost_per_unit_time
        FROM parking_booking_archive
        WHERE user_id = ? AND leaving_timestamp IS NOT NULL
    """, (user_id,))
    
    rows = c.fetchall()
    columns = [desc[0] for desc in c.description]

    spot_data = []
    for row in rows:
        record = dict(zip(columns, row))

        entry_time = datetime.strptime(record['parking_timestamp'], "%Y-%m-%d %H:%M:%S")
        exit_time = datetime.strptime(record['leaving_timestamp'], "%Y-%m-%d %H:%M:%S")
        duration_hours = round((exit_time - entry_time).total_seconds() / 3600, 2)

        record['duration_hours'] = duration_hours

        cost = round(duration_hours * record['parking_cost_per_unit_time'] , 2)
        record['cost'] = cost

        spot_data.append(record)

    conn.close()
    return render_template('history/history.html', spot_data=spot_data)