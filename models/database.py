import sqlite3

def init_db():
    conn = sqlite3.Connection("database.db")
    c = conn.cursor()

    c.execute("""
    CREATE TABLE users(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name VARCHAR(100) NOT NULL,
        email VARCHAR(30) NOT NULL UNIQUE,
        password VARCHAR(15) NOT NULL,
        phone_no VARCHAR(10) NOT NULL UNIQUE,
        city TEXT NOT NULL,
        state TEXT NOT NULL,
        address TEXT NOT NULL,
        pincode TEXT NOT NULL
        )
    """)

    c.execute("""
    CREATE TRIGGER password_length
    BEFORE INSERT ON users
    WHEN LENGTH(NEW.password) > 15
    BEGIN
        SELECT RAISE(FAIL , 'Password exceeds 15 character limit');
    END;
    """)

    c.execute("""
    CREATE TRIGGER phone_no_length
    BEFORE INSERT ON users
    WHEN LENGTH(NEW.phone_no) != 10
    BEGIN
        SELECT RAISE(FAIL , 'Invalid phone no');
    END;
    """)

    c.execute("""
    CREATE TRIGGER avoid_phone_no_duplicate
    BEFORE INSERT ON users
    WHEN EXISTS(
        SELECT * FROM users WHERE phone_no = NEW.phone_no
        )
    BEGIN
        SELECT RAISE(FAIL , 'Number is already in use');
    END;
    """)

    c.execute("""
    CREATE TRIGGER avoid_email_duplicate
    BEFORE INSERT ON users
    WHEN EXISTS(
        SELECT * FROM users WHERE email = NEW.email
        )
    BEGIN
        SELECT RAISE(FAIL , 'Email is already in use');
    END;
    """)

    c.execute("""
    CREATE TABLE admin(
        username TEXT PRIMARY KEY,
        password TEXT NOT NULL
        )
    """)

    c.execute("INSERT INTO admin(username,password) values('Admin','qwert12345')")

    c.execute("""
    CREATE TABLE parking_lot(
        id INTEGER PRIMARY KEY AUTOINCREMENT,   
        location_name TEXT NOT NULL,
        price REAL NOT NULL,
        city TEXT NOT NULL,
        state TEXT NOT NULL,
        address TEXT NOT NULL,
        pincode TEXT NOT NULL,
        total_no_of_spots INTEGER NOT NULL
        )
    """)

    c.execute("""
    CREATE TABLE parking_spot(
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        lot_id INTEGER NOT NULL,
        status TEXT check(status in ('A' , 'O')) DEFAULT 'A',
        FOREIGN KEY (lot_id) REFERENCES parking_lot(id)
        )
    """)

    c.execute("""
    CREATE TABLE reserve_parking_spot(
        id INTEGER PRIMARY KEY AUTOINCREMENT,     
        spot_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        lot_id INTEGER NOT NULL,
        parking_timestamp TEXT DEFAULT (datetime('now','localtime')),
        parking_cost_per_unit_time REAL NOT NULL,
        FOREIGN KEY (spot_id) REFERENCES parking_spot(id),
        FOREIGN KEY (user_id) REFERENCES users(id),
        FOREIGN KEY (lot_id) REFERENCES parking_lot(id)
        )
    """)

    c.execute("""
    CREATE TABLE parking_booking_archive(
        id INTEGER PRIMARY KEY AUTOINCREMENT,     
        spot_id INTEGER NOT NULL,
        user_id INTEGER NOT NULL,
        lot_id INTEGER NOT NULL,
        parking_timestamp TEXT DEFAULT (datetime('now','localtime')),
        leaving_timestamp TEXT,
        parking_cost_per_unit_time REAL NOT NULL,
        FOREIGN KEY (spot_id) REFERENCES parking_spot(id),
        FOREIGN KEY (user_id) REFERENCES users(id),
        FOREIGN KEY (lot_id) REFERENCES parking_lot(id)
        )
    """)

    c.execute("""
    CREATE TRIGGER leaving_time
    AFTER UPDATE ON parking_spot
    WHEN OLD.status = 'O' AND NEW.status = 'A'
    BEGIN
        UPDATE parking_booking_archive
        SET leaving_timestamp = datetime('now','localtime')
        WHERE lot_id = NEW.lot_id 
        AND spot_id = NEW.id;
    END;
    """)

    conn.commit()
    conn.close()

    