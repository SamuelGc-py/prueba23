from flask import render_template, request, redirect, url_for, flash, session
from flask_login import login_user, logout_user, login_required, current_user
from werkzeug.security import generate_password_hash
from datetime import datetime, date, time
from app import app, db
from models import User, Employee, Tour, Booking

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/tours')
def tours():
    tours_list = Tour.query.filter_by(is_active=True).all()
    return render_template('tours.html', tours=tours_list)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        plan = request.form.get('plan', 'basic')
        
        # Check if user already exists
        if User.query.filter_by(username=username).first():
            flash('Username already exists')
            return render_template('register.html')
        
        if User.query.filter_by(email=email).first():
            flash('Email already registered')
            return render_template('register.html')
        
        # Create new user
        user = User(username=username, email=email, plan=plan)
        user.set_password(password)
        db.session.add(user)
        db.session.commit()
        
        flash('Registration successful! Please log in.')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        
        if user and user.check_password(password) and user.is_active:
            login_user(user)
            session['user_type'] = 'user'
            return redirect(url_for('user_dashboard'))
        else:
            flash('Invalid username or password')
    
    return render_template('login.html')

@app.route('/employee/login', methods=['GET', 'POST'])
def employee_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        employee = Employee.query.filter_by(username=username).first()
        
        if employee and employee.check_password(password) and employee.is_active:
            login_user(employee)
            session['user_type'] = 'employee'
            return redirect(url_for('employee_dashboard'))
        else:
            flash('Invalid employee credentials')
    
    return render_template('employee_login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    session.pop('user_type', None)
    return redirect(url_for('index'))

@app.route('/dashboard')
@login_required
def user_dashboard():
    if session.get('user_type') != 'user':
        return redirect(url_for('employee_dashboard'))
    
    user = User.query.get(current_user.id)
    if not user:
        flash('Error al cargar información del usuario')
        return redirect(url_for('index'))
    
    # Get user's bookings
    bookings = Booking.query.filter_by(user_id=current_user.id).all()
    
    return render_template('user_dashboard.html', user=user, bookings=bookings)

@app.route('/employee/dashboard')
@login_required
def employee_dashboard():
    if session.get('user_type') != 'employee':
        return redirect(url_for('user_dashboard'))
    
    employee = Employee.query.get(current_user.id)
    users = User.query.all()
    employees = Employee.query.all() if employee.role == 'admin' else []
    
    return render_template('employee_dashboard.html', 
                          employee=employee, 
                          users=users, 
                          employees=employees)

@app.route('/upgrade-plan', methods=['POST'])
@login_required
def upgrade_plan():
    if session.get('user_type') != 'user':
        flash('Access denied')
        return redirect(url_for('index'))
    
    user = User.query.get(current_user.id)
    new_plan = request.form.get('plan')
    
    if new_plan in ['basic', 'premium']:
        user.plan = new_plan
        db.session.commit()
        flash(f'Plan updated to {new_plan.title()}!')
    else:
        flash('Invalid plan selected')
    
    return redirect(url_for('user_dashboard'))

@app.route('/tour/<int:tour_id>/book', methods=['GET', 'POST'])
@login_required
def book_tour(tour_id):
    if session.get('user_type') != 'user':
        flash('Solo los usuarios pueden realizar reservas')
        return redirect(url_for('tours'))
    
    tour = Tour.query.get_or_404(tour_id)
    user = User.query.get(current_user.id)
    
    # Check if user plan allows this tour
    if tour.plan_required == 'premium' and user.plan != 'premium':
        flash('Este tour requiere un plan Premium')
        return redirect(url_for('user_dashboard'))
    
    # Esta es la línea corregida
    tour.route_image_url = url_for('static', filename='images/foto-principal.png')

    if request.method == 'POST':
        document_type = request.form['document_type']
        document_number = request.form['document_number']
        booking_date_str = request.form['booking_date']
        booking_time_str = request.form['booking_time']
        participants = int(request.form.get('participants', 1))
        
        # Convert date and time
        booking_date = datetime.strptime(booking_date_str, '%Y-%m-%d').date()
        booking_time = datetime.strptime(booking_time_str, '%H:%M').time()
        
        # Check availability
        existing_bookings = Booking.query.filter_by(
            tour_id=tour_id,
            booking_date=booking_date,
            booking_time=booking_time,
            status='confirmed'
        ).all()
        
        total_participants = sum(b.participants for b in existing_bookings)
        
        if total_participants + participants > tour.max_capacity:
            flash(f'No hay disponibilidad para {participants} participantes en esa fecha y hora')
            return render_template('book_tour.html', tour=tour)
        
        # Create booking
        total_price = tour.price * participants
        booking = Booking(
            user_id=current_user.id,
            tour_id=tour_id,
            document_type=document_type,
            document_number=document_number,
            booking_date=booking_date,
            booking_time=booking_time,
            participants=participants,
            total_price=total_price,
            status='confirmed',
            confirmed_at=datetime.utcnow()
        )
        
        db.session.add(booking)
        db.session.commit()
        
        flash(f'¡Reserva confirmada! Total: ${total_price:.2f}')
        return redirect(url_for('user_dashboard'))
    
    return render_template('book_tour.html', tour=tour)
