from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from datetime import datetime, timedelta
import uuid
from twilio.rest import Client
import os
from werkzeug.utils import secure_filename
import bcrypt

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:@localhost/agro_app'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}

# Configuration Twilio pour WhatsApp
TWILIO_ACCOUNT_SID = 'your_twilio_account_sid'
TWILIO_AUTH_TOKEN = 'your_twilio_auth_token'
TWILIO_WHATSAPP_NUMBER = 'whatsapp:+14155238886'

twilio_client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def format_cfa(value):
    return f"{int(value):,} FCFA".replace(",", " ")

def format_date(value):
    if value:
        return value.strftime('%Y-%m-%d')  # Format compatible avec <input type="date">
    return ''

app.jinja_env.filters['cfa'] = format_cfa
app.jinja_env.filters['date'] = format_date

class User(db.Model, UserMixin):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    username = db.Column(db.String(100), nullable=False, unique=True)
    password_hash = db.Column(db.String(128), nullable=False)

class Room(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(100), nullable=False)
    num_rooms = db.Column(db.Integer, nullable=False)
    price_per_night = db.Column(db.Float, nullable=False)
    floor = db.Column(db.Integer, nullable=False)
    photos = db.Column(db.Text, nullable=True)

class Package(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    name = db.Column(db.String(100), nullable=False)
    discount = db.Column(db.Float, nullable=False)

class Designation(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    room_id = db.Column(db.String(36), db.ForeignKey('room.id'), nullable=False)
    package_id = db.Column(db.String(36), db.ForeignKey('package.id'), nullable=True)
    client_name = db.Column(db.String(100), nullable=False)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    total_cost = db.Column(db.Float, nullable=False)
    duration_type = db.Column(db.String(20), nullable=True)
    duration_value = db.Column(db.Integer, nullable=True)

class Reservation(db.Model):
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    room_id = db.Column(db.String(36), db.ForeignKey('room.id'), nullable=False)
    client_name = db.Column(db.String(100), nullable=False)
    phone_number = db.Column(db.String(20), nullable=True)
    start_date = db.Column(db.Date, nullable=False)
    end_date = db.Column(db.Date, nullable=False)
    duration_value = db.Column(db.Integer, nullable=False)
    is_active = db.Column(db.Boolean, nullable=False, default=True)

class Transaction(db.Model):
    __tablename__ = 'transaction'
    id = db.Column(db.String(36), primary_key=True, default=lambda: str(uuid.uuid4()))
    type = db.Column(db.String(20), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    reason = db.Column(db.String(200), nullable=False)
    date = db.Column(db.Date, nullable=False, default=datetime.utcnow)

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(user_id)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
            login_user(user)
            flash('Connexion réussie.', 'success')
            return redirect(url_for('index'))
        flash('Nom d\'utilisateur ou mot de passe incorrect.', 'danger')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if current_user.is_authenticated:
        return redirect(url_for('index'))
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        if User.query.filter_by(username=username).first():
            flash('Ce nom d\'utilisateur existe déjà.', 'danger')
            return redirect(url_for('register'))
        if len(password) < 6:
            flash('Le mot de passe doit contenir au moins 6 caractères.', 'danger')
            return redirect(url_for('register'))
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        new_user = User(username=username, password_hash=password_hash)
        db.session.add(new_user)
        db.session.commit()
        flash('Inscription réussie. Veuillez vous connecter.', 'success')
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash('Déconnexion réussie.', 'success')
    return redirect(url_for('login'))

@app.route('/')
@login_required
def index():
    rooms = Room.query.all()
    designations = [(designation, Room.query.get(designation.room_id).name if Room.query.get(designation.room_id) else 'Chambre inconnue') for designation in Designation.query.all()]
    return render_template('index.html', rooms=rooms, designations=designations)

@app.route('/rooms', methods=['GET', 'POST'])
@login_required
def rooms():
    if request.method == 'POST':
        name = request.form['name']
        num_rooms = int(request.form['num_rooms'])
        price_per_night = float(request.form['price_per_night'])
        floor = int(request.form['floor'])
        photos = request.files.getlist('photos')
        
        if num_rooms <= 0 or price_per_night < 0:
            flash('Le nombre de chambres et le prix doivent être positifs.', 'danger')
            return redirect(url_for('rooms'))
        
        photo_paths = []
        for photo in photos:
            if photo and allowed_file(photo.filename):
                filename = secure_filename(photo.filename)
                unique_filename = f"{uuid.uuid4()}_{filename}"
                photo.save(os.path.join(app.config['UPLOAD_FOLDER'], unique_filename))
                photo_paths.append(f"{app.config['UPLOAD_FOLDER']}/{unique_filename}")
        
        new_room = Room(
            name=name,
            num_rooms=num_rooms,
            price_per_night=price_per_night,
            floor=floor,
            photos=','.join(photo_paths) if photo_paths else None
        )
        db.session.add(new_room)
        db.session.commit()
        flash('Chambre ajoutée avec succès.', 'success')
        return redirect(url_for('rooms'))
    
    rooms = Room.query.all()
    return render_template('rooms.html', rooms=rooms)

@app.route('/rooms/delete/<id>')
@login_required
def delete_room(id):
    room = Room.query.get_or_404(id)
    if room.photos:
        for photo_path in room.photos.split(','):
            try:
                os.remove(photo_path)
            except OSError:
                pass
    db.session.delete(room)
    db.session.commit()
    flash('Chambre supprimée.', 'success')
    return redirect(url_for('rooms'))

@app.route('/rooms/edit/<id>', methods=['GET', 'POST'])
@login_required
def edit_room(id):
    room = Room.query.get_or_404(id)
    if request.method == 'POST':
        room.name = request.form['name']
        room.num_rooms = int(request.form['num_rooms'])
        room.price_per_night = float(request.form['price_per_night'])
        room.floor = int(request.form['floor'])
        photos = request.files.getlist('photos')
        remove_photos = request.form.getlist('remove_photos')
        
        if room.num_rooms <= 0 or room.price_per_night < 0:
            flash('Le nombre de chambres et le prix doivent être positifs.', 'danger')
            return redirect(url_for('edit_room', id=id))
        
        current_photos = room.photos.split(',') if room.photos else []
        for photo_path in remove_photos:
            if photo_path in current_photos:
                try:
                    os.remove(photo_path)
                    current_photos.remove(photo_path)
                except OSError:
                    pass
        
        new_photos = []
        for photo in photos:
            if photo and allowed_file(photo.filename):
                filename = secure_filename(photo.filename)
                unique_filename = f"{uuid.uuid4()}_{filename}"
                photo.save(os.path.join(app.config['UPLOAD_FOLDER'], unique_filename))
                new_photos.append(f"{app.config['UPLOAD_FOLDER']}/{unique_filename}")
        
        room.photos = ','.join(current_photos + new_photos) if (current_photos + new_photos) else None
        db.session.commit()
        flash('Chambre mise à jour.', 'success')
        return redirect(url_for('rooms'))

    return render_template('edit_room.html', room=room)

@app.route('/rooms/share/<id>', methods=['GET', 'POST'])
@login_required
def share_room_photos(id):
    room = Room.query.get_or_404(id)
    if request.method == 'POST':
        phone_number = request.form['phone_number']
        if not phone_number:
            flash('Veuillez fournir un numéro WhatsApp.', 'danger')
            return redirect(url_for('share_room_photos', id=id))
        
        if not room.photos:
            flash('Aucune photo disponible pour cette chambre.', 'danger')
            return redirect(url_for('rooms'))
        
        try:
            for photo_path in room.photos.split(','):
                message = twilio_client.messages.create(
                    body=f"Photo de la chambre {room.name}",
                    media_url=[f"http://localhost:5000/{photo_path}"],
                    from_=TWILIO_WHATSAPP_NUMBER,
                    to=f"whatsapp:{phone_number}"
                )
            flash('Photos envoyées via WhatsApp.', 'success')
        except Exception as e:
            flash(f'Erreur lors de l\'envoi des photos : {str(e)}', 'danger')
        
        return redirect(url_for('rooms'))
    
    return render_template('share_photos.html', room=room)

@app.route('/packages', methods=['GET', 'POST'])
@login_required
def packages():
    if request.method == 'POST':
        name = request.form['name']
        discount = float(request.form['discount'])
        if discount < 0:
            flash('La réduction ne peut pas être négative.', 'danger')
            return redirect(url_for('packages'))
        new_package = Package(name=name, discount=discount)
        db.session.add(new_package)
        db.session.commit()
        flash('Forfait ajouté avec succès.', 'success')
        return redirect(url_for('packages'))
    packages = Package.query.all()
    return render_template('packages.html', packages=packages)

@app.route('/packages/delete/<id>')
@login_required
def delete_package(id):
    package = Package.query.get_or_404(id)
    db.session.delete(package)
    db.session.commit()
    flash('Forfait supprimé.', 'success')
    return redirect(url_for('packages'))

@app.route('/packages/edit/<id>', methods=['GET', 'POST'])
@login_required
def edit_package(id):
    package = Package.query.get_or_404(id)
    if request.method == 'POST':
        package.name = request.form['name']
        package.discount = float(request.form['discount'])
        if package.discount < 0:
            flash('La réduction ne peut pas être négative.', 'danger')
            return redirect(url_for('edit_package', id=package.id))
        db.session.commit()
        flash('Forfait mis à jour.', 'success')
        return redirect(url_for('packages'))
    return render_template('edit_package.html', package=package)

@app.route('/designations', methods=['GET', 'POST'])
@login_required
def designations():
    if request.method == 'POST':
        room_id = request.form['room_id']
        package_id = request.form.get('package_id')
        client_name = request.form['client_name']
        try:
            start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%d').date()
        except ValueError:
            flash('Date de début invalide.', 'danger')
            return redirect(url_for('designations'))
        
        duration_type = request.form['duration_type']
        duration_value = request.form.get('duration_value')
        end_date_str = request.form.get('end_date')
        total_cost_str = request.form.get('total_cost')
        
        room = Room.query.get_or_404(room_id)
        package = Package.query.get(package_id) if package_id else None
        
        if duration_type == 'nights':
            if end_date_str:
                try:
                    end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
                    if end_date <= start_date:
                        flash('La date de fin doit être postérieure à la date de début.', 'danger')
                        return redirect(url_for('designations'))
                    duration_value = (end_date - start_date).days
                except ValueError:
                    flash('Date de fin invalide.', 'danger')
                    return redirect(url_for('designations'))
            elif duration_value:
                try:
                    duration_value = int(duration_value)
                    if duration_value <= 0:
                        flash('Le nombre de nuits doit être positif.', 'danger')
                        return redirect(url_for('designations'))
                    end_date = start_date + timedelta(days=duration_value)
                except ValueError:
                    flash('Nombre de nuits invalide.', 'danger')
                    return redirect(url_for('designations'))
            else:
                flash('Veuillez fournir soit la date de fin, soit le nombre de nuits.', 'danger')
                return redirect(url_for('designations'))
            
            auto_total_cost = duration_value * room.price_per_night
            if package:
                auto_total_cost -= duration_value * package.discount
            
            try:
                total_cost = float(total_cost_str) if total_cost_str else auto_total_cost
            except ValueError:
                flash('Coût total invalide.', 'danger')
                return redirect(url_for('designations'))
        elif duration_type == 'week':
            end_date = start_date + timedelta(weeks=1)
            duration_value = 7
            try:
                total_cost = float(total_cost_str) if total_cost_str else room.price_per_night * 7
            except ValueError:
                flash('Coût total invalide.', 'danger')
                return redirect(url_for('designations'))
        elif duration_type == 'month':
            end_date = start_date + timedelta(days=30)
            duration_value = 30
            try:
                total_cost = float(total_cost_str) if total_cost_str else room.price_per_night * 30
            except ValueError:
                flash('Coût total invalide.', 'danger')
                return redirect(url_for('designations'))
        else:
            flash('Type de durée invalide.', 'danger')
            return redirect(url_for('designations'))
        
        if total_cost < 0:
            flash('Le coût total ne peut pas être négatif.', 'danger')
            return redirect(url_for('designations'))
        
        new_designation = Designation(
            room_id=room_id,
            package_id=package_id,
            client_name=client_name,
            start_date=start_date,
            end_date=end_date,
            total_cost=total_cost,
            duration_type=duration_type,
            duration_value=duration_value
        )
        db.session.add(new_designation)
        db.session.commit()
        flash('Désignation ajoutée avec succès.', 'success')
        return redirect(url_for('designations'))
    
    rooms = Room.query.all()
    packages = Package.query.all()
    designations = [(designation, Room.query.get(designation.room_id).name if Room.query.get(designation.room_id) else 'Chambre inconnue') for designation in Designation.query.all()]
    return render_template('designations.html', rooms=rooms, packages=packages, designations=designations)

@app.route('/designations/delete/<id>')
@login_required
def delete_designation(id):
    designation = Designation.query.get_or_404(id)
    db.session.delete(designation)
    db.session.commit()
    flash('Désignation supprimée.', 'success')
    return redirect(url_for('designations'))

@app.route('/designations/edit/<id>', methods=['GET', 'POST'])
@login_required
def edit_designation(id):
    designation = Designation.query.get_or_404(id)
    if request.method == 'POST':
        designation.room_id = request.form['room_id']
        designation.package_id = request.form.get('package_id')
        designation.client_name = request.form['client_name']
        try:
            designation.start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%d').date()
        except ValueError:
            flash('Date de début invalide.', 'danger')
            return redirect(url_for('edit_designation', id=id))
        
        duration_type = request.form['duration_type']
        duration_value = request.form.get('duration_value')
        end_date_str = request.form.get('end_date')
        total_cost_str = request.form.get('total_cost')
        
        room = Room.query.get_or_404(designation.room_id)
        package = Package.query.get(designation.package_id) if designation.package_id else None
        
        if duration_type == 'nights':
            if end_date_str:
                try:
                    end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
                    if end_date <= designation.start_date:
                        flash('La date de fin doit être postérieure à la date de début.', 'danger')
                        return redirect(url_for('edit_designation', id=id))
                    duration_value = (end_date - designation.start_date).days
                except ValueError:
                    flash('Date de fin invalide.', 'danger')
                    return redirect(url_for('edit_designation', id=id))
            elif duration_value:
                try:
                    duration_value = int(duration_value)
                    if duration_value <= 0:
                        flash('Le nombre de nuits doit être positif.', 'danger')
                        return redirect(url_for('edit_designation', id=id))
                    end_date = designation.start_date + timedelta(days=duration_value)
                except ValueError:
                    flash('Nombre de nuits invalide.', 'danger')
                    return redirect(url_for('edit_designation', id=id))
            else:
                flash('Veuillez fournir soit la date de fin, soit le nombre de nuits.', 'danger')
                return redirect(url_for('edit_designation', id=id))
            
            auto_total_cost = duration_value * room.price_per_night
            if package:
                auto_total_cost -= duration_value * package.discount
            
            try:
                designation.total_cost = float(total_cost_str) if total_cost_str else auto_total_cost
            except ValueError:
                flash('Coût total invalide.', 'danger')
                return redirect(url_for('edit_designation', id=id))
        elif duration_type == 'week':
            end_date = designation.start_date + timedelta(weeks=1)
            duration_value = 7
            try:
                designation.total_cost = float(total_cost_str) if total_cost_str else room.price_per_night * 7
            except ValueError:
                flash('Coût total invalide.', 'danger')
                return redirect(url_for('edit_designation', id=id))
        elif duration_type == 'month':
            end_date = designation.start_date + timedelta(days=30)
            duration_value = 30
            try:
                designation.total_cost = float(total_cost_str) if total_cost_str else room.price_per_night * 30
            except ValueError:
                flash('Coût total invalide.', 'danger')
                return redirect(url_for('edit_designation', id=id))
        else:
            flash('Type de durée invalide.', 'danger')
            return redirect(url_for('edit_designation', id=id))
        
        if designation.total_cost < 0:
            flash('Le coût total ne peut pas être négatif.', 'danger')
            return redirect(url_for('edit_designation', id=id))
        
        designation.end_date = end_date
        designation.duration_type = duration_type
        designation.duration_value = duration_value
        db.session.commit()
        flash('Désignation mise à jour.', 'success')
        return redirect(url_for('designations'))

    rooms = Room.query.all()
    packages = Package.query.all()
    return render_template('edit_designation.html', designation=designation, rooms=rooms, packages=packages)

@app.route('/designations/receipt/<id>')
@login_required
def print_receipt(id):
    designation = Designation.query.get_or_404(id)
    room = Room.query.get_or_404(designation.room_id)
    package = Package.query.get(designation.package_id) if designation.package_id else None
    return render_template('print_receipt.html', designation=designation, room=room, package=package)

@app.route('/reservations', methods=['GET', 'POST'])
@login_required
def reservations():
    if request.method == 'POST':
        room_id = request.form['room_id']
        client_name = request.form['client_name']
        phone_number = request.form.get('phone_number')
        try:
            start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%d').date()
        except ValueError:
            flash('Date de début invalide.', 'danger')
            return redirect(url_for('reservations'))
        
        end_date_str = request.form.get('end_date')
        duration_value = request.form.get('duration_value')
        is_active = request.form.get('is_active') == 'on'
        send_whatsapp = request.form.get('send_whatsapp') == 'on'
        force_booking = request.form.get('force_booking') == 'on'
        
        room = Room.query.get_or_404(room_id)
        
        if end_date_str:
            try:
                end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
                if end_date <= start_date:
                    flash('La date de fin doit être postérieure à la date de début.', 'danger')
                    return redirect(url_for('reservations'))
                duration_value = (end_date - start_date).days
            except ValueError:
                flash('Date de fin invalide.', 'danger')
                return redirect(url_for('reservations'))
        elif duration_value:
            try:
                duration_value = int(duration_value)
                if duration_value <= 0:
                    flash('Le nombre de nuits doit être positif.', 'danger')
                    return redirect(url_for('reservations'))
                end_date = start_date + timedelta(days=duration_value)
            except ValueError:
                flash('Nombre de nuits invalide.', 'danger')
                return redirect(url_for('reservations'))
        else:
            flash('Veuillez fournir soit la date de fin, soit le nombre de nuits.', 'danger')
            return redirect(url_for('reservations'))
        
        if is_active and not force_booking:
            conflicting_reservations = Reservation.query.filter(
                Reservation.room_id == room_id,
                Reservation.is_active == True,
                Reservation.start_date <= end_date,
                Reservation.end_date >= start_date
            ).all()
            if conflicting_reservations:
                flash(f'La chambre est déjà réservée pour cette période. Voulez-vous continuer ?', 'warning')
                return render_template('reservations.html', 
                                     rooms=Room.query.all(),
                                     reservations=[(res, Room.query.get(res.room_id).name) for res in Reservation.query.all()],
                                     conflict=True,
                                     form_data=request.form)
        
        new_reservation = Reservation(
            room_id=room_id,
            client_name=client_name,
            phone_number=phone_number,
            start_date=start_date,
            end_date=end_date,
            duration_value=duration_value,
            is_active=is_active
        )
        db.session.add(new_reservation)
        db.session.commit()
        
        if send_whatsapp and phone_number:
            try:
                message = twilio_client.messages.create(
                    body=f"Vous avez confirmé votre réservation pour une durée de {duration_value} nuits.",
                    from_=TWILIO_WHATSAPP_NUMBER,
                    to=f"whatsapp:{phone_number}"
                )
                flash('Réservation ajoutée et message WhatsApp envoyé.', 'success')
            except Exception as e:
                flash(f'Réservation ajoutée, mais erreur lors de l\'envoi du message WhatsApp : {str(e)}', 'warning')
        else:
            flash('Réservation ajoutée avec succès.', 'success')
        
        return redirect(url_for('reservations'))
    
    rooms = Room.query.all()
    reservations = [(reservation, Room.query.get(reservation.room_id).name if Room.query.get(reservation.room_id) else 'Chambre inconnue') for reservation in Reservation.query.all()]
    return render_template('reservations.html', rooms=rooms, reservations=reservations, conflict=False, form_data={})

@app.route('/reservations/delete/<id>')
@login_required
def delete_reservation(id):
    reservation = Reservation.query.get_or_404(id)
    db.session.delete(reservation)
    db.session.commit()
    flash('Réservation supprimée.', 'success')
    return redirect(url_for('reservations'))

@app.route('/reservations/edit/<id>', methods=['GET', 'POST'])
@login_required
def edit_reservation(id):
    reservation = Reservation.query.get_or_404(id)
    if request.method == 'POST':
        reservation.room_id = request.form['room_id']
        reservation.client_name = request.form['client_name']
        reservation.phone_number = request.form.get('phone_number')
        try:
            reservation.start_date = datetime.strptime(request.form['start_date'], '%Y-%m-%d').date()
        except ValueError:
            flash('Date de début invalide.', 'danger')
            return redirect(url_for('edit_reservation', id=id))
        
        end_date_str = request.form.get('end_date')
        duration_value = request.form.get('duration_value')
        reservation.is_active = request.form.get('is_active') == 'on'
        send_whatsapp = request.form.get('send_whatsapp') == 'on'
        force_booking = request.form.get('force_booking') == 'on'
        
        room = Room.query.get_or_404(reservation.room_id)
        
        if end_date_str:
            try:
                end_date = datetime.strptime(end_date_str, '%Y-%m-%d').date()
                if end_date <= reservation.start_date:
                    flash('La date de fin doit être postérieure à la date de début.', 'danger')
                    return redirect(url_for('edit_reservation', id=id))
                duration_value = (end_date - reservation.start_date).days
            except ValueError:
                flash('Date de fin invalide.', 'danger')
                return redirect(url_for('edit_reservation', id=id))
        elif duration_value:
            try:
                duration_value = int(duration_value)
                if duration_value <= 0:
                    flash('Le nombre de nuits doit être positif.', 'danger')
                    return redirect(url_for('edit_reservation', id=id))
                end_date = reservation.start_date + timedelta(days=duration_value)
            except ValueError:
                flash('Nombre de nuits invalide.', 'danger')
                return redirect(url_for('edit_reservation', id=id))
        else:
            flash('Veuillez fournir soit la date de fin, soit le nombre de nuits.', 'danger')
            return redirect(url_for('edit_reservation', id=id))
        
        if reservation.is_active and not force_booking:
            conflicting_reservations = Reservation.query.filter(
                Reservation.room_id == reservation.room_id,
                Reservation.is_active == True,
                Reservation.start_date <= end_date,
                Reservation.end_date >= reservation.start_date,
                Reservation.id != reservation.id
            ).all()
            if conflicting_reservations:
                flash(f'La chambre est déjà réservée pour cette période. Voulez-vous continuer ?', 'warning')
                return render_template('edit_reservation.html', 
                                     reservation=reservation,
                                     rooms=Room.query.all(),
                                     conflict=True,
                                     form_data=request.form)
        
        reservation.end_date = end_date
        reservation.duration_value = duration_value
        db.session.commit()
        
        if send_whatsapp and reservation.phone_number:
            try:
                message = twilio_client.messages.create(
                    body=f"Vous avez modifié votre réservation pour une durée de {duration_value} nuits.",
                    from_=TWILIO_WHATSAPP_NUMBER,
                    to=f"whatsapp:{reservation.phone_number}"
                )
                flash('Réservation mise à jour et message WhatsApp envoyé.', 'success')
            except Exception as e:
                flash(f'Réservation mise à jour, mais erreur lors de l\'envoi du message WhatsApp : {str(e)}', 'warning')
        else:
            flash('Réservation mise à jour.', 'success')
        
        return redirect(url_for('reservations'))
    
    rooms = Room.query.all()
    return render_template('edit_reservation.html', reservation=reservation, rooms=rooms, conflict=False, form_data={})

@app.route('/transactions', methods=['GET', 'POST'])
@login_required
def transactions():
    if request.method == 'POST':
        type = request.form['type']
        amount = float(request.form['amount'])
        reason = request.form['reason']
        if amount <= 0:
            flash('Le montant doit être positif.', 'danger')
            return redirect(url_for('transactions'))
        new_transaction = Transaction(type=type, amount=amount, reason=reason)
        db.session.add(new_transaction)
        db.session.commit()
        flash('Transaction enregistrée.', 'success')
        return redirect(url_for('transactions'))
    transactions = Transaction.query.all()
    return render_template('transactions.html', transactions=transactions)

@app.route('/transactions/delete/<id>')
@login_required
def delete_transaction(id):
    transaction = Transaction.query.get_or_404(id)
    db.session.delete(transaction)
    db.session.commit()
    flash('Transaction supprimée.', 'success')
    return redirect(url_for('transactions'))

@app.route('/transactions/edit/<id>', methods=['GET', 'POST'])
@login_required
def edit_transaction(id):
    transaction = Transaction.query.get_or_404(id)
    if request.method == 'POST':
        transaction.type = request.form['type']
        transaction.amount = float(request.form['amount'])
        transaction.reason = request.form['reason']
        if transaction.amount <= 0:
            flash('Le montant doit être positif.', 'danger')
            return redirect(url_for('edit_transaction', id=id))
        db.session.commit()
        flash('Transaction mise à jour.', 'success')
        return redirect(url_for('transactions'))
    return render_template('edit_transaction.html', transaction=transaction)

@app.route('/statistics')
@login_required
def statistics():
    total_designations_revenue = sum(designation.total_cost for designation in Designation.query.all())
    total_income = sum(t.amount for t in Transaction.query.filter_by(type='income').all()) + total_designations_revenue
    total_expense = sum(t.amount for t in Transaction.query.filter_by(type='expense').all())
    total_revenue = total_income - total_expense
    
    week_ago = datetime.utcnow() - timedelta(days=7)
    weekly_designations_revenue = sum(designation.total_cost for designation in Designation.query.filter(Designation.start_date >= week_ago).all())
    weekly_income = sum(t.amount for t in Transaction.query.filter_by(type='income').filter(Transaction.date >= week_ago).all()) + weekly_designations_revenue
    weekly_expense = sum(t.amount for t in Transaction.query.filter_by(type='expense').filter(Transaction.date >= week_ago).all())
    
    month_ago = datetime.utcnow() - timedelta(days=30)
    monthly_designations_revenue = sum(designation.total_cost for designation in Designation.query.filter(Designation.start_date >= month_ago).all())
    monthly_income = sum(t.amount for t in Transaction.query.filter_by(type='income').filter(Transaction.date >= month_ago).all()) + monthly_designations_revenue
    monthly_expense = sum(t.amount for t in Transaction.query.filter_by(type='expense').filter(Transaction.date >= month_ago).all())
    
    year_ago = datetime.utcnow() - timedelta(days=365)
    yearly_designations_revenue = sum(designation.total_cost for designation in Designation.query.filter(Designation.start_date >= year_ago).all())
    yearly_income = sum(t.amount for t in Transaction.query.filter_by(type='income').filter(Transaction.date >= year_ago).all()) + yearly_designations_revenue
    yearly_expense = sum(t.amount for t in Transaction.query.filter_by(type='expense').filter(Transaction.date >= year_ago).all())
    
    rooms = Room.query.all()
    room_designations = [
        {
            'name': room.name,
            'total_cost': sum(designation.total_cost for designation in Designation.query.filter_by(room_id=room.id).all())
        }
        for room in rooms
    ]
    
    return render_template('statistics.html', total_revenue=total_revenue, total_income=total_income, total_expense=total_expense,
                          weekly_income=weekly_income, weekly_expense=weekly_expense,
                          monthly_income=monthly_income, monthly_expense=monthly_expense,
                          yearly_income=yearly_income, yearly_expense=yearly_expense,
                          total_designations_revenue=total_designations_revenue, room_designations=room_designations)

@app.route('/search')
@login_required
def search():
    query = request.args.get('query')
    rooms = Room.query.filter(Room.name.like(f'%{query}%')).all() if query else Room.query.all()
    return render_template('rooms.html', rooms=rooms)

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)