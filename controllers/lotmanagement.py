from flask import Blueprint, render_template, request, redirect, url_for, flash
import sqlite3

lot_bp = Blueprint('lot', __name__)
create_lot_bp = Blueprint('create_lot', __name__)
edit_lot_bp = Blueprint('edit_lot', __name__)
edit_price_bp = Blueprint('edit_price', __name__)
edit_count_bp = Blueprint('edit_count', __name__)
delete_lot_bp = Blueprint('delete_lot', __name__)


@lot_bp.route('/admindashboard/managelots')
def managelots():
    return render_template('lot_management/managelots.html')

@create_lot_bp.route('/admindashboard/managelots/create', methods=['GET', 'POST'])
def createlot():
    if request.method == 'POST':
        location_name = request.form['location_name'].title()
        address = request.form['address'].title()
        city = request.form['city'].capitalize()
        state = request.form['state'].capitalize()
        pincode = request.form['pincode']
        total_no_of_spots = int(request.form['total_no_of_spots'])
        price = float(request.form['price'])

        conn = sqlite3.connect('database.db')
        c = conn.cursor()

        c.execute(" SELECT * FROM parking_lot WHERE address=? AND pincode=?", (address, pincode))
        existing = c.fetchone()

        if existing:
            conn.close()
            flash("Lot already exists", "danger")
            return render_template('lot_management/createlots.html')

        c.execute("""
            INSERT INTO parking_lot (location_name, price, address, pincode, total_no_of_spots, city, state)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (location_name, price, address, pincode, total_no_of_spots, city, state))

        lot_id = c.lastrowid  

        for i in range(total_no_of_spots):
            c.execute("INSERT INTO parking_spot (id, lot_id, status) VALUES (?, ?, 'A')", (i+1, lot_id,))

        conn.commit()
        conn.close()

        return redirect(url_for('lot.managelots'))

    return render_template('lot_management/createlots.html')

@edit_lot_bp.route('/admindashboard/managelots/edit')
def editlot():
    return render_template('lot_management/updatechoice.html')

@edit_price_bp.route('/admindashboard/managelots/edit/price', methods=['GET', 'POST'])
def editprice():
    if request.method == 'POST':
        location_name = request.form['location_name'].title()
        address = request.form['address'].title()
        city = request.form['city'].capitalize()
        state = request.form['state'].capitalize()
        new_price = float(request.form['price'])

        conn = sqlite3.connect('database.db')
        c = conn.cursor()

        c.execute(" SELECT * FROM parking_lot WHERE location_name=? AND address=? AND city=? AND state=?", (location_name, address, city, state))
        lot = c.fetchone()

        if not lot:
            conn.close()
            flash("Lot not found", "danger")
            return render_template('lot_management/editprice.html')

        lot_id = lot[0]

        c.execute("""
            UPDATE parking_lot 
            SET price = ? WHERE id = ?
        """, (new_price,  lot_id))

        conn.commit()
        conn.close()

        return redirect(url_for('lot.managelots'))

    return render_template('lot_management/editprice.html')

@edit_count_bp.route('/admindashboard/managelots/edit/count', methods=['GET', 'POST'])
def editcount():
    if request.method == 'POST':
        location_name = request.form['location_name'].title()
        address = request.form['address'].title()
        city = request.form['city'].capitalize()
        state = request.form['state'].capitalize()
        new_spots = int(request.form['total_no_of_spots'])

        conn = sqlite3.connect('database.db')
        c = conn.cursor()

        c.execute(" SELECT * FROM parking_lot WHERE location_name=? AND address=? AND city=? AND state=?", (location_name, address, city, state))
        lot = c.fetchone()

        if not lot:
            conn.close()
            flash("Lot not found", "danger")
            return render_template('lot_management/editcount.html')

        lot_id = lot[0]
        old_spot_count = lot[1]

        c.execute("""
            UPDATE parking_lot 
            total_no_of_spots = ? WHERE id = ?
        """, (new_spots, lot_id))

        if new_spots > old_spot_count:
            for _ in range(new_spots - old_spot_count):
                c.execute("""
                    INSERT INTO parking_spot (lot_id, status)
                    VALUES (?, 'A')
                """, (lot_id,))
        elif new_spots < old_spot_count:
            c.execute("""
                SELECT id FROM parking_spot 
                WHERE lot_id = ? AND status = 'A' 
                ORDER BY id DESC 
                LIMIT ?
            """, (lot_id, old_spot_count - new_spots))
            removable_spots = c.fetchall()

            for spot in removable_spots:
                c.execute("DELETE FROM parking_spot WHERE id = ?", (spot[0],))

        conn.commit()
        conn.close()

        return redirect(url_for('lot.managelots'))

    return render_template('lot_management/editcount.html')

@delete_lot_bp.route('/admindashboard/managelots/delete', methods=['GET', 'POST'])
def deletelot():
    if request.method == 'POST':
        location_name = request.form['location_name'].title()
        address = request.form['address'].title()
        city = request.form['city'].capitalize()
        state = request.form['state'].capitalize()

        conn = sqlite3.connect('database.db')
        c = conn.cursor()

        c.execute("SELECT id FROM parking_lot WHERE location_name=? AND address=? AND city=? AND state=?", (location_name, address, city, state))
        lot = c.fetchone()

        if not lot:
            conn.close()
            flash("Lot not found", "danger")
            return render_template('lot_management/deletelots.html')

        lot_id = lot[0]

        c.execute("DELETE FROM parking_spot WHERE lot_id=?", (lot_id,))
        c.execute("DELETE FROM parking_lot WHERE id=?", (lot_id,))

        conn.commit()
        conn.close()

        return redirect(url_for('lot.managelots'))

    return render_template('lot_management/deletelots.html')