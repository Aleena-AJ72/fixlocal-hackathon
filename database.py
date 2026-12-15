import sqlite3

DB_NAME = 'database.db'

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cur = conn.cursor()

    cur.execute('''CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        role TEXT NOT NULL,
        location TEXT
    )''')

    cur.execute('''CREATE TABLE IF NOT EXISTS services (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        provider_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        category TEXT NOT NULL,
        description TEXT,
        price INTEGER NOT NULL,
        location TEXT NOT NULL
    )''')

    cur.execute('''CREATE TABLE IF NOT EXISTS bookings (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        customer_id INTEGER NOT NULL,
        service_id INTEGER NOT NULL,
        booking_date TEXT NOT NULL,
        time_slot TEXT NOT NULL,
        address TEXT NOT NULL,
        notes TEXT,
        is_urgent INTEGER DEFAULT 0,
        status TEXT DEFAULT 'Pending',
        rating INTEGER,
        review TEXT
    )''')

    # Pre-load demo accounts & 4 services only if empty
    if cur.execute('SELECT COUNT(*) FROM users').fetchone()[0] == 0:
        cur.executemany(
            'INSERT INTO users (name, email, password, role, location) VALUES (?, ?, ?, ?, ?)',
            [
                ('Anjali Nair', 'customer@demo.com', '1234', 'customer', 'Thodupuzha'),
                ('Raju Krishnan', 'raju@demo.com', '1234', 'provider', 'Thodupuzha'),
                ('Suresh Menon', 'suresh@demo.com', '1234', 'provider', 'Kochi'),
                ('Anand Varghese', 'anand@demo.com', '1234', 'provider', 'Muvattupuzha'),
                ('Meera Nair', 'meera@demo.com', '1234', 'provider', 'Thodupuzha'),
            ]
        )
        cur.executemany(
            'INSERT INTO services (provider_id, title, category, description, price, location) VALUES (?, ?, ?, ?, ?, ?)',
            [
                (2, 'Home Wiring & Inverter Repair', 'Electrician', 'Quick troubleshooting for short circuits, MCB replacement, ceiling fan installation, and inverter setup.', 300, 'Thodupuzha'),
                (3, 'Leakage Fix & Bathroom Fittings', 'Plumber', 'Pipe leak repairs, tap/mixer replacement, water tank float valve setup, and blockage clearing.', 250, 'Kochi'),
                (4, 'Doorstep Two-Wheeler & Car Breakdown', 'Mechanic', 'Battery jumpstart, puncture repair, brake adjustment, and emergency roadside diagnostics.', 350, 'Muvattupuzha'),
                (5, 'Class 10 & Plus Two Maths / Physics Tutor', 'Tutor', 'One-on-one home or online exam preparation, problem-solving sessions, and doubt clearing.', 400, 'Thodupuzha'),
            ]
        )
        cur.execute('''
            INSERT INTO bookings (customer_id, service_id, booking_date, time_slot, address, notes, is_urgent, status)
            VALUES (1, 1, '2026-12-16', '10:00 AM - 12:00 PM', 'Near Municipal Bus Stand, Thodupuzha', 'Inverter tripping when AC turns on', 1, 'Pending')
        ''')

    conn.commit()
    conn.close()

def get_all_services():
    conn = get_db()
    services = conn.execute('''
        SELECT services.*, users.name AS provider_name
        FROM services
        JOIN users ON services.provider_id = users.id
    ''').fetchall()
    conn.close()
    return services

def add_booking(customer_id, service_id, booking_date, time_slot, address, notes, is_urgent):
    conn = get_db()
    conn.execute('''
        INSERT INTO bookings (customer_id, service_id, booking_date, time_slot, address, notes, is_urgent, status)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'Pending')
    ''', (customer_id, service_id, booking_date, time_slot, address, notes, is_urgent))
    conn.commit()
    conn.close()

def authenticate_user(email, password):
    conn = get_db()
    user = conn.execute(
        'SELECT * FROM users WHERE email = ? AND password = ?',
        (email, password)
    ).fetchone()
    conn.close()
    return user

def register_user(name, email, password, role, location):
    conn = get_db()
    cur = conn.cursor()
    cur.execute(
        'INSERT INTO users (name, email, password, role, location) VALUES (?, ?, ?, ?, ?)',
        (name, email, password, role, location)
    )
    conn.commit()
    user_id = cur.lastrowid
    conn.close()
    return user_id

def get_user_by_email(email):
    conn = get_db()
    user = conn.execute('SELECT * FROM users WHERE email = ?', (email,)).fetchone()
    conn.close()
    return user

def get_customer_bookings(customer_id):
    conn = get_db()
    bookings = conn.execute('''
        SELECT bookings.*, services.title AS service_title, services.price, users.name AS provider_name
        FROM bookings
        JOIN services ON bookings.service_id = services.id
        JOIN users ON services.provider_id = users.id
        WHERE bookings.customer_id = ?
        ORDER BY bookings.id DESC
    ''', (customer_id,)).fetchall()
    conn.close()
    return bookings

def get_provider_data(provider_id):
    conn = get_db()
    services = conn.execute('SELECT * FROM services WHERE provider_id = ?', (provider_id,)).fetchall()
    requests_list = conn.execute('''
        SELECT bookings.*, services.title AS service_title, users.name AS customer_name
        FROM bookings
        JOIN services ON bookings.service_id = services.id
        JOIN users ON bookings.customer_id = users.id
        WHERE services.provider_id = ?
        ORDER BY bookings.is_urgent DESC, bookings.id DESC
    ''', (provider_id,)).fetchall()
    conn.close()
    return services, requests_list

def add_service(provider_id, title, category, description, price, location):
    conn = get_db()
    conn.execute('''
        INSERT INTO services (provider_id, title, category, description, price, location)
        VALUES (?, ?, ?, ?, ?, ?)
    ''', (provider_id, title, category, description, price, location))
    conn.commit()
    conn.close()

def update_booking_status(booking_id, status):
    conn = get_db()
    conn.execute('UPDATE bookings SET status = ? WHERE id = ?', (status, booking_id))
    conn.commit()
    conn.close()

def add_booking_review(booking_id, rating, review):
    conn = get_db()
    conn.execute('UPDATE bookings SET rating = ?, review = ? WHERE id = ?', (rating, review, booking_id))
    conn.commit()
    conn.close()