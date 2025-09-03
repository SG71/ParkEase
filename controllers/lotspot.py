from flask import Blueprint, render_template
import sqlite3

view_lot_bp = Blueprint('view_lots', __name__)

@view_lot_bp.route('/admindashboard/viewlots')
def viewlots():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()

    c.execute("SELECT * FROM parking_lot")
    lots = c.fetchall()
    lot_columns = [desc[0] for desc in c.description] 

    lot_list = []
    for lot in lots:
        lot_dict = dict(zip(lot_columns, lot))

        c.execute("SELECT id, status FROM parking_spot WHERE lot_id = ?", (lot_dict['id'],))
        spots = c.fetchall()
        spot_columns = [desc[0] for desc in c.description]

        lot_dict['spots'] = [dict(zip(spot_columns, spot)) for spot in spots]

        lot_list.append(lot_dict)

    conn.close()
    return render_template('lot_and_spot/viewlots.html', lots=lot_list)
