from flask import Flask, render_template, request, redirect, url_for, session, send_file, flash
import mysql.connector
from datetime import datetime
from config import DB_HOST, DB_USER, DB_PASSWORD, DB_NAME
from utils import get_db_connection, export_to_excel, export_to_pdf

app = Flask(__name__)
app.secret_key = 'super_secret_key'

# Routes pour inscription et connexion
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO managers (username, password) VALUES (%s, %s)", (username, password))
            conn.commit()
            flash('Inscription réussie !', 'success')
            return redirect(url_for('login'))
        except mysql.connector.IntegrityError:
            flash('Nom d\'utilisateur déjà pris.', 'error')
        finally:
            cursor.close()
            conn.close()
    return render_template('register.html')

@app.route('/', methods=['GET', 'POST'])
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        identifier = request.form['identifier']
        password = request.form['password']
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Check if manager
        cursor.execute("SELECT * FROM managers WHERE username = %s AND password = %s", (identifier, password))
        manager = cursor.fetchone()
        if manager:
            session['user_type'] = 'manager'
            session['user_id'] = manager['id']
            return redirect(url_for('dashboard'))
        
        # Check if responsible (using phone as identifier)
        cursor.execute("SELECT * FROM zones WHERE phone = %s AND password = %s", (identifier, password))
        zone = cursor.fetchone()
        if zone:
            session['user_type'] = 'responsible'
            session['user_id'] = zone['id']  # zone_id as user_id for responsible
            return redirect(url_for('apt_recruits'))
        
        flash('Identifiant ou mot de passe incorrect.', 'error')
        cursor.close()
        conn.close()
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('login'))

# Dashboard manager
@app.route('/dashboard')
def dashboard():
    if 'user_type' not in session or session['user_type'] != 'manager':
        return redirect(url_for('login'))
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    
    # Zones
    cursor.execute("SELECT z.*, COUNT(r.id) as recruit_count FROM zones z LEFT JOIN recruits r ON z.id = r.zone_id WHERE z.manager_id = %s GROUP BY z.id", (session['user_id'],))
    zones = cursor.fetchall()
    
    # Total recruits
    cursor.execute("SELECT COUNT(*) as total FROM recruits r JOIN zones z ON r.zone_id = z.id WHERE z.manager_id = %s", (session['user_id'],))
    total = cursor.fetchone()['total']
    
    cursor.close()
    conn.close()
    return render_template('dashboard.html', zones=zones, total=total)

# Ajout zone (CRUD: Create)
@app.route('/add_zone', methods=['GET', 'POST'])
def add_zone():
    if 'user_type' not in session or session['user_type'] != 'manager':
        return redirect(url_for('login'))
    if request.method == 'POST':
        name = request.form['name']
        responsible_name = request.form['responsible_name']
        grade = request.form['grade']
        phone = request.form['phone']
        password = request.form['password']
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO zones (name, responsible_name, grade, phone, password, manager_id) VALUES (%s, %s, %s, %s, %s, %s)",
                           (name, responsible_name, grade, phone, password, session['user_id']))
            conn.commit()
            flash('Zone ajoutée !', 'success')
            return redirect(url_for('dashboard'))
        except mysql.connector.IntegrityError:
            flash('Téléphone déjà utilisé.', 'error')
        finally:
            cursor.close()
            conn.close()
    return render_template('add_zone.html')

# Édition zone (CRUD: Update)
@app.route('/edit_zone/<int:zone_id>', methods=['GET', 'POST'])
def edit_zone(zone_id):
    if 'user_type' not in session or session['user_type'] != 'manager':
        return redirect(url_for('login'))
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM zones WHERE id = %s AND manager_id = %s", (zone_id, session['user_id']))
    zone = cursor.fetchone()
    if not zone:
        flash('Zone non trouvée.', 'error')
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        name = request.form['name']
        responsible_name = request.form['responsible_name']
        grade = request.form['grade']
        phone = request.form['phone']
        password = request.form['password']
        cursor.execute("UPDATE zones SET name=%s, responsible_name=%s, grade=%s, phone=%s, password=%s WHERE id=%s",
                       (name, responsible_name, grade, phone, password, zone_id))
        conn.commit()
        flash('Zone mise à jour !', 'success')
        return redirect(url_for('dashboard'))
    cursor.close()
    conn.close()
    return render_template('edit_zone.html', zone=zone)

# Suppression zone (CRUD: Delete)
@app.route('/delete_zone/<int:zone_id>')
def delete_zone(zone_id):
    if 'user_type' not in session or session['user_type'] != 'manager':
        return redirect(url_for('login'))
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM zones WHERE id = %s AND manager_id = %s", (zone_id, session['user_id']))
    conn.commit()
    cursor.close()
    conn.close()
    flash('Zone supprimée !', 'success')
    return redirect(url_for('dashboard'))

# Détail zone
@app.route('/zone/<int:zone_id>')
def zone_detail(zone_id):
    if 'user_type' not in session or session['user_type'] != 'manager':
        return redirect(url_for('login'))
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM zones WHERE id = %s AND manager_id = %s", (zone_id, session['user_id']))
    zone = cursor.fetchone()
    if not zone:
        return redirect(url_for('dashboard'))
    cursor.execute("SELECT * FROM recruits WHERE zone_id = %s AND status = 'apt'", (zone_id,))
    apt_recruits = cursor.fetchall()
    cursor.execute("SELECT * FROM recruits WHERE zone_id = %s AND status = 'inapt'", (zone_id,))
    inapt_recruits = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('zone_detail.html', zone=zone, apt_recruits=apt_recruits, inapt_recruits=inapt_recruits)

# Ajout recrue (pour responsible) (CRUD: Create)
@app.route('/add_recruit', methods=['GET', 'POST'])
def add_recruit():
    if 'user_type' not in session or session['user_type'] != 'responsible':
        return redirect(url_for('login'))
    if request.method == 'POST':
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        address = request.form['address']
        dob_str = request.form['dob']
        dob = datetime.strptime(dob_str, '%Y-%m-%d').date()
        birthplace = request.form['birthplace']
        height = float(request.form['height'])
        blood_group = request.form['blood_group']
        status = request.form['status']
        phone = request.form['phone']
        id_card = request.form['id_card']
        zone_id = session['user_id']
        conn = get_db_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO recruits (first_name, last_name, address, dob, birthplace, height, blood_group, status, phone, id_card, zone_id)
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """, (first_name, last_name, address, dob, birthplace, height, blood_group, status, phone, id_card, zone_id))
            conn.commit()
            flash('Recrue ajoutée !', 'success')
            return redirect(url_for('apt_recruits'))
        except mysql.connector.IntegrityError:
            flash('Numéro de carte ID déjà utilisé.', 'error')
        finally:
            cursor.close()
            conn.close()
    return render_template('add_recruit.html')

# Édition recrue (CRUD: Update)
@app.route('/edit_recruit/<int:recruit_id>', methods=['GET', 'POST'])
def edit_recruit(recruit_id):
    if 'user_type' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    if session['user_type'] == 'responsible':
        cursor.execute("SELECT * FROM recruits WHERE id = %s AND zone_id = %s", (recruit_id, session['user_id']))
    else:  # manager
        cursor.execute("SELECT r.* FROM recruits r JOIN zones z ON r.zone_id = z.id WHERE r.id = %s AND z.manager_id = %s", (recruit_id, session['user_id']))
    recruit = cursor.fetchone()
    if not recruit:
        flash('Recrue non trouvée.', 'error')
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        # Similaire à add, mais UPDATE
        first_name = request.form['first_name']
        last_name = request.form['last_name']
        address = request.form['address']
        dob_str = request.form['dob']
        dob = datetime.strptime(dob_str, '%Y-%m-%d').date()
        birthplace = request.form['birthplace']
        height = float(request.form['height'])
        blood_group = request.form['blood_group']
        status = request.form['status']
        phone = request.form['phone']
        id_card = request.form['id_card']
        cursor.execute("""
            UPDATE recruits SET first_name=%s, last_name=%s, address=%s, dob=%s, birthplace=%s, height=%s, blood_group=%s, status=%s, phone=%s, id_card=%s
            WHERE id=%s
        """, (first_name, last_name, address, dob, birthplace, height, blood_group, status, phone, id_card, recruit_id))
        conn.commit()
        flash('Recrue mise à jour !', 'success')
        return redirect(url_for('apt_recruits' if status == 'apt' else 'inapt_recruits'))
    recruit['dob'] = recruit['dob'].strftime('%Y-%m-%d')
    cursor.close()
    conn.close()
    return render_template('edit_recruit.html', recruit=recruit)

# Suppression recrue (CRUD: Delete)
@app.route('/delete_recruit/<int:recruit_id>')
def delete_recruit(recruit_id):
    if 'user_type' not in session:
        return redirect(url_for('login'))
    conn = get_db_connection()
    cursor = conn.cursor()
    if session['user_type'] == 'responsible':
        cursor.execute("DELETE FROM recruits WHERE id = %s AND zone_id = %s", (recruit_id, session['user_id']))
    else:
        cursor.execute("DELETE r FROM recruits r JOIN zones z ON r.zone_id = z.id WHERE r.id = %s AND z.manager_id = %s", (recruit_id, session['user_id']))
    conn.commit()
    cursor.close()
    conn.close()
    flash('Recrue supprimée !', 'success')
    return redirect(request.referrer or url_for('dashboard'))

# Listes recrues aptes/inaptes (avec recherche et export)
def get_recruits(status, search=None, for_manager=False):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    query = "SELECT r.*, z.name as zone_name FROM recruits r JOIN zones z ON r.zone_id = z.id WHERE r.status = %s"
    params = [status]
    if search:
        query += " AND (r.first_name LIKE %s OR r.last_name LIKE %s OR r.id_card LIKE %s)"
        search_term = f"%{search}%"
        params.extend([search_term, search_term, search_term])
    if not for_manager:
        query += " AND r.zone_id = %s"
        params.append(session['user_id'])
    else:
        query += " AND z.manager_id = %s"
        params.append(session['user_id'])
        query += " ORDER BY z.name"
    cursor.execute(query, params)
    recruits = cursor.fetchall()
    cursor.close()
    conn.close()
    return recruits

@app.route('/apt_recruits', methods=['GET', 'POST'])
def apt_recruits():
    if 'user_type' not in session:
        return redirect(url_for('login'))
    search = request.form.get('search') if request.method == 'POST' else None
    for_manager = session['user_type'] == 'manager'
    recruits = get_recruits('apt', search, for_manager)
    return render_template('apt_recruits.html', recruits=recruits, status='apt', for_manager=for_manager)

@app.route('/inapt_recruits', methods=['GET', 'POST'])
def inapt_recruits():
    if 'user_type' not in session:
        return redirect(url_for('login'))
    search = request.form.get('search') if request.method == 'POST' else None
    for_manager = session['user_type'] == 'manager'
    recruits = get_recruits('inapt', search, for_manager)
    return render_template('inapt_recruits.html', recruits=recruits, status='inapt', for_manager=for_manager)

# Exports
@app.route('/export/<status>/<format>')
def export(status, format):
    if 'user_type' not in session:
        return redirect(url_for('login'))
    for_manager = session['user_type'] == 'manager'
    recruits = get_recruits(status, None, for_manager)
    if format == 'excel':
        buffer = export_to_excel(recruits, f'recruits_{status}.xlsx')
        return send_file(buffer, as_attachment=True, download_name=f'recruits_{status}.xlsx', mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
    elif format == 'pdf':
        buffer = export_to_pdf(recruits, f'recruits_{status}.pdf')
        return send_file(buffer, as_attachment=True, download_name=f'recruits_{status}.pdf', mimetype='application/pdf')

if __name__ == '__main__':
    app.run(debug=True)