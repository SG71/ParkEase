from flask import Blueprint, render_template, request, session
import sqlite3

release_spot_bp = Blueprint('release', __name__)

@release_spot_bp.route('/userdashboard/releasespot', methods=['GET', 'POST'])
def releasespot():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row 
    c = conn.cursor()
    user_id = session.get('user_id')
    
    if request.method == 'POST':
        spot_id = request.form['spot_id']

        c.execute("""
            SELECT spot_id, user_id, lot_id, parking_timestamp, parking_cost_per_unit_time
            FROM reserve_parking_spot
            WHERE spot_id = ? AND user_id = ?
        """, (spot_id, user_id))
        reservation = c.fetchone()

        if reservation:
            c.execute("""
                INSERT INTO parking_booking_archive 
                (spot_id, user_id, lot_id, parking_timestamp, parking_cost_per_unit_time)
                VALUES (?, ?, ?, ?, ?)
            """, (
                reservation['spot_id'],
                reservation['user_id'],
                reservation['lot_id'],
                reservation['parking_timestamp'],
                reservation['parking_cost_per_unit_time']
            ))

            c.execute("DELETE FROM reserve_parking_spot WHERE spot_id = ? AND user_id = ?", (spot_id, user_id))
            c.execute("UPDATE parking_spot SET status = 'A' WHERE id = ?", (spot_id,))
            conn.commit()

    c.execute("""
        SELECT lot_id, spot_id, parking_timestamp, parking_cost_per_unit_time
        FROM reserve_parking_spot
        WHERE user_id = ? 
    """, (user_id,))
    
    rows = c.fetchall()
    spot_data = [dict(row) for row in rows] 

    conn.close()
    return render_template('release/releasespot.html', spot_data=spot_data)
