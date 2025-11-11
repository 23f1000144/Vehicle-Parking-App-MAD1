from flask import Flask, render_template, request, redirect, url_for, flash, session
from models import db, Admin, User, ParkingLot, ParkingSpot, Reservation
from werkzeug.security import generate_password_hash,check_password_hash
from datetime import datetime
import math
from sqlalchemy import func


app = Flask(__name__)
app.secret_key = "secret"  


app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///4W__parking.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False


db.init_app(app)

def create_admin():
    admin = Admin.query.first()
    if admin is None:
        admin = Admin(
            username='admin@gmail.com',
            password=generate_password_hash('adminpassword'), 
            fullname='Sumesha',
            role='Admin',
            address='Admin',
            pincode='222222'
        )
        db.session.add(admin)
        db.session.commit()
        print("Admin user created.")


@app.route('/', methods=['GET', 'POST'])
def user_login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username).first()

        if user and user.password == password:  
            session['user_id'] = user.id  
            session['username'] = user.username  
            flash("Login successful!", "success")
            user_id = session.get('user_id')
            reservations = db.session.query(Reservation, ParkingSpot, ParkingLot) \
            .select_from(Reservation) \
            .join(ParkingSpot, Reservation.spot_id == ParkingSpot.id) \
            .join(ParkingLot, ParkingSpot.lot_id == ParkingLot.id) \
            .filter(Reservation.user_id == user_id) \
            .order_by(Reservation.parking_timestamp.desc()) \
            .limit(2).all() 
            for res, spot, lot in reservations:
                if not res.leaving_timestamp:
                    now = datetime.now()
                    duration_hours = (now - res.parking_timestamp).total_seconds() / 3600
                    res.temp_cost = math.ceil(duration_hours) * lot.price_per_hour
                else:
                    res.temp_cost = res.parking_cost
            return render_template('user_home.html',username=session['username'],reservations=reservations)

            # return render_template('user_home.html',username=session['username'],reservations=reservations,cost=cost)

        else:
            flash("Invalid username or password", "danger")

    return render_template("user_login.html")


@app.route('/user_signup')
def user_signup():
    return render_template('user_signup.html')

@app.route('/admin_login',methods=['GET','POST'])
def admin_login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()

        if user:
            if check_password_hash(user.password, password):  
                print("Password matched.")
                return redirect(url_for('admin_home'))  
            else:
                error = "Invalid password"
                return render_template('admin_login.html', error=error)
        else:
            error = "Invalid username"
            return render_template('admin_login.html', error=error)
        

    return render_template('admin_login.html')


@app.route('/admin_home')
def admin_home():
    parking_lots = ParkingLot.query.all()
    return render_template('admin_home.html', parking_lots=parking_lots)

@app.route('/user_list')
def user_list():
    users = User.query.all()[1:]
    return render_template('user_list.html', users=users)



@app.route('/admin_search', methods=['GET', 'POST'])
def admin_search():
    user_results = []
    lot_results = []
    user_query = request.form.get('user_query')
    lot_query = request.form.get('lot_query')
    search_type = request.form.get('search_type')

    if request.method == 'POST':
        if user_query:
            user_results = User.query.filter(
                ((User.username.ilike(f"%{user_query}%")) |
                (User.fullname.ilike(f"%{user_query}%"))) &
                (User.username != 'admin@gmail.com')
                ).all()
            
        elif lot_query:
            if search_type == 'location':
                lot_results = ParkingLot.query.filter(
                ParkingLot.prime_location_name.ilike(f"%{lot_query}%")
                ).all()
            elif search_type == 'pincode':
                lot_results = ParkingLot.query.filter(
                ParkingLot.pin_code.ilike(f"%{lot_query}%")
                ).all()
            else:  # All
                lot_results = ParkingLot.query.filter(
                (ParkingLot.prime_location_name.ilike(f"%{lot_query}%")) |
                (ParkingLot.pin_code.ilike(f"%{lot_query}%"))
                ).all()

    return render_template('admin_search.html',
                           user_results=user_results,
                           lot_results=lot_results,
                           user_query=user_query,
                           lot_query=lot_query)

@app.route('/admin_search_users', methods=['POST'])
def admin_search_users():
    user_query = request.form.get('user_query')
    user_results = User.query.filter(
        ((User.username.ilike(f"%{user_query}%")) |
         (User.fullname.ilike(f"%{user_query}%"))) &
        (User.username != 'admin@gmail.com')).all()
    for user in user_results:
        print(user)
    return render_template('admin_search.html', user_results=user_results,user_query=user_query)


@app.route('/admin_search_lots', methods=['POST'])
def admin_search_lots():
    lot_results = []
    lot_query = request.form.get('lot_query')
    search_type = request.form.get('search_type')
    if search_type == 'location':
        lot_results = ParkingLot.query.filter(
            ParkingLot.prime_location_name.ilike(f"%{lot_query}%")
            ).all()
    elif search_type == 'pincode':
        lot_results = ParkingLot.query.filter(
        ParkingLot.pin_code.ilike(f"%{lot_query}%")
        ).all()
    else:  
        lot_results = ParkingLot.query.filter(
        (ParkingLot.prime_location_name.ilike(f"%{lot_query}%")) |
        (ParkingLot.pin_code.ilike(f"%{lot_query}%"))
        ).all()
    
    print(lot_query)
    if lot_results:
        for lot in lot_results:
            print(lot)

    return render_template('admin_search.html', lot_results=lot_results,lot_query=lot_query)



@app.route('/new_registration', methods=['GET', 'POST'])
def new_registration():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        fullname = request.form['fullname']
        address = request.form['address']
        pincode = request.form['pincode']

        existing_user = User.query.filter_by(username=username).first()
        if existing_user:
            flash('Username already exists. Please choose a different one.', 'danger')
            return redirect(url_for('new_registration'))

        new_user = User(
            username=username,
            password=password,  
            fullname=fullname,
            address=address,
            pincode=pincode
        )
        db.session.add(new_user)
        db.session.commit()

        flash('Registration successful! Please log in.', 'success')
        return redirect(url_for('user_login'))
    return render_template('user_signup.html')

@app.route('/user_home')
def user_home():
    user_id = session.get('user_id')
    reservations = db.session.query(Reservation, ParkingSpot, ParkingLot) \
    .select_from(Reservation) \
    .join(ParkingSpot, Reservation.spot_id == ParkingSpot.id) \
    .join(ParkingLot, ParkingSpot.lot_id == ParkingLot.id) \
    .filter(Reservation.user_id == user_id) \
    .order_by(Reservation.parking_timestamp.desc()) \
    .limit(2).all()
    for res, spot, lot in reservations:
        if not res.leaving_timestamp:
            now = datetime.now()
            duration_hours = (now - res.parking_timestamp).total_seconds() / 3600
            res.temp_cost = math.ceil(duration_hours) * lot.price_per_hour
        else:
            res.temp_cost = res.parking_cost

    return render_template('user_home.html',username=session['username'],reservations=reservations)

@app.route('/recent_history')
def recent_history():
    user_id = session.get('user_id')
    reservations = db.session.query(Reservation, ParkingSpot, ParkingLot) \
    .select_from(Reservation) \
    .join(ParkingSpot, Reservation.spot_id == ParkingSpot.id) \
    .join(ParkingLot, ParkingSpot.lot_id == ParkingLot.id) \
    .filter(Reservation.user_id == user_id) \
    .order_by(Reservation.parking_timestamp.desc()) \
    .all()

    for res, spot, lot in reservations:
        if not res.leaving_timestamp:
            now = datetime.now()
            duration_hours = (now - res.parking_timestamp).total_seconds() / 3600
            res.temp_cost = math.ceil(duration_hours) * lot.price_per_hour
        else:
            res.temp_cost = res.parking_cost
    return render_template('recent_history.html',
                           username=session['username'],
                           reservations=reservations)


@app.route('/add_parking_lot', methods=['GET', 'POST'])
def add_parking_lot():
    if request.method == 'POST':
        prime_location_name = request.form['prime_location_name']
        price = request.form['price']
        address = request.form['address']
        pincode = request.form['pincode']
        number_of_spots = int(request.form['number_of_spots'])

        new_lot = ParkingLot(
            prime_location_name=prime_location_name,
            price_per_hour=price,
            address=address,
            pin_code=pincode,
            number_of_spots=number_of_spots,
        )

        db.session.add(new_lot)
        db.session.commit()

        for spot_number in range(1, number_of_spots + 1):
            spot = ParkingSpot(
            lot_id=new_lot.id,
            spot_number=spot_number,  
            status='A',  
        )
            db.session.add(spot)
        db.session.commit()
 

        flash('Parking lot added successfully!', 'success')
        return redirect(url_for('admin_home'))  
    
    return render_template('add_parking_lot.html')  


@app.route('/edit_parking_lot/<int:lot_id>', methods=['GET', 'POST'])
def edit_parking_lot(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    current_spot_count = lot.number_of_spots
    current_spots = lot.spots

    if request.method == 'POST':
        lot.prime_location_name = request.form['prime_location_name']
        lot.price = request.form['price']
        lot.address = request.form['address']
        lot.pincode = request.form['pincode']

        new_spot_count = int(request.form['number_of_spots'])

        existing_numbers = sorted([spot.spot_number for spot in current_spots if spot.spot_number is not None])
        empty_spots = [spot for spot in current_spots if spot.status == 'A']
        deletable_spots = empty_spots  
        occupied_spots = [spot for spot in current_spots if spot.status == 'O']

        if new_spot_count < len(occupied_spots):
            flash(f"Cannot reduce spots below number of occupied spots: {len(occupied_spots)}", "danger")
            return redirect(url_for('edit_parking_lot', lot_id=lot.id))


        if new_spot_count > current_spot_count:
            spots_to_add = new_spot_count - current_spot_count
            existing_numbers = [spot.spot_number for spot in lot.spots]
            existing_set = set(existing_numbers)

            new_numbers = []
            next_number = int(max(existing_set))+1
            while len(new_numbers) < spots_to_add:
                if next_number not in existing_set:
                    new_numbers.append(next_number)
                next_number += 1

            for num in new_numbers:
                db.session.add(ParkingSpot(status='A', lot_id=lot.id, spot_number=num))


        elif new_spot_count < current_spot_count:
            spots_to_remove = current_spot_count - new_spot_count

            if len(deletable_spots) >= spots_to_remove:
                for spot in deletable_spots[:spots_to_remove]:
                    db.session.delete(spot)
            else:
                flash(f"Only {len(deletable_spots)} spots are truly deletable. Cannot reduce by {spots_to_remove}.", "danger")
                return redirect(url_for('edit_parking_lot', lot_id=lot.id))

        lot.number_of_spots = new_spot_count
        db.session.commit()
        flash("Parking lot updated successfully!", "success")
        return redirect(url_for('admin_home'))

    return render_template("edit_parking_lot.html", lot=lot)


@app.route('/delete_parking_lot/<int:lot_id>', methods=['POST'])
def delete_parking_lot(lot_id):
    lot = ParkingLot.query.get_or_404(lot_id)
    
    occupied_spots = ParkingSpot.query.filter_by(lot_id=lot_id, status='O').all()
    
    if occupied_spots:
        flash('Cannot delete the lot: Some spots are currently occupied.', 'danger')
        return redirect(url_for('admin_home'))

    ParkingSpot.query.filter_by(lot_id=lot_id).delete()
    db.session.delete(lot)
    db.session.commit()
    flash('Parking lot deleted successfully!', 'success')
    return redirect(url_for('admin_home'))



@app.route('/delete_spot/<int:spot_id>', methods=['POST'])
def delete_spot(spot_id):
    spot = ParkingSpot.query.get_or_404(spot_id)

    if spot.status == 'O':
        flash('Cannot delete an occupied spot!', 'danger')
        return redirect(url_for('view_spot', lot_id=spot.lot_id, spot_id=spot.id))

    lot = ParkingLot.query.get(spot.lot_id)

    db.session.delete(spot)
    if lot and lot.number_of_spots > 0:
        lot.number_of_spots -= 1

    db.session.commit()
    flash('Spot deleted and lot updated successfully.', 'success')
    return redirect(url_for('admin_home'))

@app.route('/edit_user/<int:user_id>', methods=['GET', 'POST'])
def edit_user(user_id):
    user = User.query.get_or_404(user_id)
    
    if request.method == 'POST':
        
        user.fullname = request.form['fullname']
        user.username = request.form['username']
        user.address = request.form['address']
        user.pincode = request.form['pincode']
        
        
        db.session.commit()
        
        flash('User updated successfully!', 'success')
        return redirect(url_for('user_list'))
    
    return render_template('edit_user.html', user=user)

@app.route('/delete_user/<int:user_id>', methods=['POST'])
def delete_user(user_id):
    user = User.query.get_or_404(user_id)
    active_reservations = Reservation.query.filter(
    Reservation.user_id == user.id,
    Reservation.leaving_timestamp.is_(None)).all()


    if active_reservations:
        flash("Cannot delete user with active reservations", "danger")
        return redirect(url_for('user_list'))
    else:
        db.session.delete(user)
        db.session.commit()
    
    flash('User deleted successfully!', 'Success')
    return redirect(url_for('user_list'))

@app.route('/parking_lot/<int:lot_id>/spot/<int:spot_id>')
def view_spot(lot_id, spot_id):
    
    spot = ParkingSpot.query.filter_by(id=spot_id, lot_id=lot_id).first_or_404()
    return render_template('view_spot.html', spot=spot)


@app.route('/search_parking', methods=['GET', 'POST'])
def search_parking():
    search_query = ''
    search_type = 'all'
    results = []

    user_id = session.get('user_id')
    reservations = db.session.query(Reservation, ParkingSpot, ParkingLot) \
    .select_from(Reservation) \
    .join(ParkingSpot, Reservation.spot_id == ParkingSpot.id) \
    .join(ParkingLot, ParkingSpot.lot_id == ParkingLot.id) \
    .filter(Reservation.user_id == user_id) \
    .order_by(Reservation.parking_timestamp.desc()) \
    .limit(2).all()
    
    if request.method == 'POST':
        search_query = request.form['search_query']
        search_type = request.form['search_type']

        if search_type == 'location':
            results = ParkingLot.query.filter(ParkingLot.prime_location_name.ilike(f"%{search_query}%")).all()
        elif search_type == 'pincode':
            results = ParkingLot.query.filter(ParkingLot.pin_code.ilike(f"%{search_query}%")).all()
        else: 
            results = ParkingLot.query.filter(
                (ParkingLot.prime_location_name.ilike(f"%{search_query}%")) |
                (ParkingLot.pin_code.ilike(f"%{search_query}%")) |
                (ParkingLot.address.ilike(f"%{search_query}%"))
            ).all()
        
        for lot in results:
            lot.available = ParkingSpot.query.filter_by(lot_id=lot.id, status='A').count()
        
        

    return render_template('user_search.html', results=results, search_query=search_query, search_type=search_type,username=session['username'])


@app.route('/confirm_booking/<int:lot_id>', methods=['GET', 'POST'])
def confirm_booking(lot_id):
    lot = ParkingLot.query.get(lot_id)
    spot = ParkingSpot.query.filter_by(lot_id=lot_id, status='A').order_by(ParkingSpot.spot_number).first()
    user = User.query.get(session.get('user_id'))  

    if request.method == 'POST':
        vehicle_number = request.form.get('vehicle_number')
        
        spot.status = 'O'
        spot.vehicle_number = vehicle_number

        reservation = Reservation(
            spot_id=spot.id,
            user_id=user.id,
            vehicle_number=vehicle_number,
            parking_timestamp=datetime.now(),  
            leaving_timestamp=None,           
            parking_cost=0.0           
        )

        try:
            db.session.add(reservation)
            db.session.commit()
            flash("Booking confirmed!", "success")
            return redirect(url_for('user_home'))
        except Exception as e:
            db.session.rollback()
            flash(f"Error: {str(e)}", "danger")

    return render_template('confirm_booking.html', spot=spot, lot=lot, user=user)


@app.route('/edit_vehicle/<int:spot_id>', methods=['POST'])
def edit_vehicle(spot_id):
    spot = ParkingSpot.query.get_or_404(spot_id)
    new_vehicle_number = request.form.get('vehicle_number')

    if new_vehicle_number:
        spot.vehicle_number = new_vehicle_number
        db.session.commit()
        flash('Vehicle number updated successfully!', 'success')
    else:
        flash('Vehicle number cannot be empty.', 'warning')

    return redirect(url_for('user_home'))  

@app.route('/release_page/<int:reservation_id>', methods=['GET', 'POST'])
def release_page(reservation_id):
    reservation = Reservation.query.get_or_404(reservation_id)
    spot = ParkingSpot.query.get_or_404(reservation.spot_id)
    lot = ParkingLot.query.get_or_404(spot.lot_id)

    now = datetime.now()
    cost = 0

    if reservation.parking_timestamp:
        duration = (now - reservation.parking_timestamp).total_seconds() / 3600
        cost = math.ceil(duration) * lot.price_per_hour

    if request.method == 'POST':
        reservation.leaving_timestamp = now
        reservation.parking_cost = cost

        spot.status = 'A'
        spot.vehicle_number = None

        db.session.commit()

        flash("Spot released successfully. Total cost: ₹{:.2f}".format(cost), "success")
        return redirect(url_for('user_home'))

    return render_template('release_page.html', reservation=reservation, spot=spot, lot=lot, now=now, cost=cost)

@app.route('/user_summary')
def user_summary():
    if 'username' not in session:
        flash("Please log in to view your summary", "warning")
        return redirect(url_for('login')) 

    user = User.query.filter_by(username=session['username']).first()

    summary = (
        db.session.query(
            ParkingLot.prime_location_name,
            func.count(Reservation.id).label('usage_count')
        )
        .join(ParkingSpot, ParkingSpot.lot_id == ParkingLot.id)
        .join(Reservation, Reservation.spot_id == ParkingSpot.id)
        .filter(Reservation.user_id == user.id)
        .group_by(ParkingLot.prime_location_name)
        .all()
    )

    labels = [row[0] for row in summary]
    counts = [row[1] for row in summary]

    return render_template('user_summary.html', labels=labels, counts=counts)

@app.route('/user_profile')
def user_profile():
    username = session.get('username')
    if not username:
        return redirect(url_for('login'))

    user = User.query.filter_by(username=username).first_or_404()
    return render_template('user_profile.html', user=user)


@app.route('/edit_profile', methods=['GET', 'POST'])
def edit_user_profile():
    username = session.get('username')
    if not username:
        return redirect(url_for('login'))

    user = User.query.filter_by(username=username).first_or_404()

    if request.method == 'POST':
        user.fullname = request.form['fullname']
        user.email = request.form['email']
        user.address = request.form['address']
        user.pincode = request.form['pincode']
        db.session.commit()
        flash('Profile updated successfully!', 'success')
        return redirect(url_for('user_profile'))

    return render_template('edit_user_profile.html', user=user)


@app.route('/occupied_slot_details/<int:spot_id>')
def occupied_slot_details(spot_id):
    spot = ParkingSpot.query.get_or_404(spot_id)
    reservation = Reservation.query.filter_by(spot_id=spot_id, leaving_timestamp=None).first()
    user = User.query.get(reservation.user_id)
    lot = ParkingLot.query.get(spot.lot_id)

    duration_hours = (datetime.now() - reservation.parking_timestamp).total_seconds() / 3600
    estimated_cost = math.ceil(duration_hours) * lot.price_per_hour

    return render_template('occupied_slot_details.html', spot=spot, reservation=reservation, user=user, estimated_cost=estimated_cost)

@app.route('/admin_summary')
def admin_summary():
    lots = ParkingLot.query.all()

    available_count = sum(spot.status == 'A' for lot in lots for spot in lot.spots)
    occupied_count = sum(spot.status == 'O' for lot in lots for spot in lot.spots)

    lot_names = []
    lot_revenues = []
    for lot in lots:
        reservations = Reservation.query.join(ParkingSpot).filter(ParkingSpot.lot_id == lot.id, Reservation.parking_cost.isnot(None)).all()
        total = sum(res.parking_cost for res in reservations)
        lot_names.append(lot.prime_location_name)
        lot_revenues.append(total)

    return render_template(
        'admin_summary.html',
        available_count=available_count,
        occupied_count=occupied_count,
        lot_names=lot_names,
        lot_revenues=lot_revenues
    )


with app.app_context():
    db.create_all() 
    create_admin()

if __name__ == '__main__':
    app.run(debug=True)
