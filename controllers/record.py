from flask import Blueprint, render_template
import sqlite3
from datetime import datetime
from collections import defaultdict

archived_parking_record_bp = Blueprint('archivedparkingrecord', __name__)
active_parking_record_bp = Blueprint('activeparkingrecord', __name__)

@archived_parking_record_bp.route('/admindashboard/archivedrecorddetails')
def archiverecorddetails():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row  
    c = conn.cursor()

    c.execute("""
        SELECT user_id, lot_id, spot_id, parking_timestamp, leaving_timestamp, parking_cost_per_unit_time
        FROM parking_booking_archive
        ORDER BY parking_timestamp DESC
    """)
    rows = c.fetchall()

    bookings = defaultdict(list)
    for row in rows:
        entry = datetime.strptime(row['parking_timestamp'], "%Y-%m-%d %H:%M:%S")
        exit = datetime.strptime(row['leaving_timestamp'], "%Y-%m-%d %H:%M:%S")
        duration = round((exit - entry).total_seconds() / 3600, 2)
        date = entry.date().isoformat()
        row = dict(row)
        cost = round(duration * row['parking_cost_per_unit_time'], 2)
        row['duration_hours'] = duration
        row['cost'] = cost
        bookings[date].append(row)

    conn.close()
    return render_template('record/archivedparkingrecord.html', booking_data=bookings)

@active_parking_record_bp.route('/admindashboard/activerecorddetails')
def activerecorddetails():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row  
    c = conn.cursor()

    c.execute("""
        SELECT user_id, lot_id, spot_id, parking_timestamp, parking_cost_per_unit_time
        FROM reserve_parking_spot
        ORDER BY parking_timestamp DESC
    """)
    rows = c.fetchall()

    bookings = defaultdict(list)
    for row in rows:
        entry = datetime.strptime(row['parking_timestamp'], "%Y-%m-%d %H:%M:%S")
        date = entry.date().isoformat()
        row = dict(row)
        bookings[date].append(row)

    conn.close()
    return render_template('record/activeparkingrecord.html', booking_data=bookings)