import sqlite3
from flask import Flask, render_template, request, redirect, url_for, session
from database import (
    init_db, get_all_services, add_booking,
    authenticate_user, register_user, get_user_by_email,
    get_customer_bookings, get_provider_data, add_service,
    update_booking_status, add_booking_review
)

app = Flask(__name__, template_folder='template')
app.secret_key = 'fixlocal_hackathon_secret'

@app.route('/')
def home():
    services = get_all_services()
    return render_template('index.html', services=services)

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'register':
            try:
                user_id = register_user(
                    request.form['name'],
                    request.form['email'],
                    request.form['password'],
                    request.form['role'],
                    request.form.get('location', 'Thodupuzha')
                )
                session['user_id'] = user_id
                session['user_name'] = request.form['name']
                session['role'] = request.form['role']
                return redirect(url_for('provider' if session['role'] == 'provider' else 'customer'))
            except sqlite3.IntegrityError:
                error = 'Email already registered. Please log in.'
        else:
            user = authenticate_user(request.form['email'], request.form['password'])
            if user:
                session['user_id'] = user['id']
                session['user_name'] = user['name']
                session['role'] = user['role']
                return redirect(url_for('provider' if user['role'] == 'provider' else 'customer'))
            error = 'Invalid email or password.'
    return render_template('login.html', error=error)

@app.route('/demo/<role>')
def demo_login(role):
    email = 'raju@demo.com' if role == 'provider' else 'customer@demo.com'
    user = get_user_by_email(email)
    if user:
        session['user_id'] = user['id']
        session['user_name'] = user['name']
        session['role'] = user['role']
    return redirect(url_for('provider' if role == 'provider' else 'customer'))

@app.route('/book', methods=['POST'])
def create_booking():
    customer_id = session.get('user_id', 1)
    add_booking(
        customer_id,
        request.form['service_id'],
        request.form['booking_date'],
        request.form['time_slot'],
        request.form['address'],
        request.form.get('notes', ''),
        1 if request.form.get('is_urgent') else 0
    )
    return redirect(url_for('customer'))

@app.route('/customer')
def customer():
    customer_id = session.get('user_id', 1)
    bookings = get_customer_bookings(customer_id)
    return render_template('customer.html', bookings=bookings)

@app.route('/provider')
def provider():
    provider_id = session.get('user_id', 2) if session.get('role') == 'provider' else 2
    services, requests_list = get_provider_data(provider_id)
    return render_template('provider.html', services=services, requests=requests_list)

@app.route('/provider/add_service', methods=['POST'])
def create_service():
    provider_id = session.get('user_id', 2) if session.get('role') == 'provider' else 2
    add_service(
        provider_id,
        request.form['title'],
        request.form['category'],
        request.form['description'],
        request.form['price'],
        request.form['location']
    )
    return redirect(url_for('provider'))

@app.route('/booking/<int:booking_id>/status', methods=['POST'])
def change_status(booking_id):
    update_booking_status(booking_id, request.form['status'])
    return redirect(url_for('provider'))

@app.route('/booking/<int:booking_id>/review', methods=['POST'])
def submit_review(booking_id):
    add_booking_review(booking_id, request.form['rating'], request.form['review'])
    return redirect(url_for('customer'))

if __name__ == '__main__':
    init_db()
    app.run(debug=True)