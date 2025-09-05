from flask import Blueprint, render_template, request, session
import sqlite3

spot_booking_bp = Blueprint('spot_booking', __name__)

@spot_booking_bp.route('/userashboard/viewlots', methods=["GET", "POST"])
def viewlots():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row  
    c = conn.cursor()

    if request.method == "POST":
        spot_id = request.form['spot_id']
        lot_id = request.form['lot_id']
        user_id = session.get('user_id')

        c.execute("SELECT price FROM parking_lot WHERE id = ?", (lot_id,))
        price_row = c.fetchone()
        price = price_row['price']

        c.execute("UPDATE parking_spot SET status = 'O' WHERE id = ? AND lot_id = ?", (spot_id, lot_id))

        c.execute("""
            INSERT INTO reserve_parking_spot (spot_id, user_id, lot_id, parking_cost_per_unit_time)
            VALUES (?, ?, ?, ?)
        """, (spot_id, user_id, lot_id, price))

        conn.commit()

    c.execute("SELECT * FROM parking_lot")
    lots = c.fetchall()

    lot_list = []
    for lot in lots:
        lot_dict = dict(lot)
        
        c.execute("SELECT id, status FROM parking_spot WHERE lot_id = ?", (lot['id'],))
        spots = c.fetchall()
        lot_dict['spots'] = [dict(spot) for spot in spots]

        lot_list.append(lot_dict)

    conn.close()  

    return render_template('book/spotbooking.html', lots=lot_list)


