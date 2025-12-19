from flask import Flask, render_template, request, redirect, url_for, flash, send_file, session
from flask_sqlalchemy import SQLAlchemy
from config import Config
from models import db, Bakery, User, Agent, Expense, Absence, SalaryAdvance, Followup, Relica
from forms import LoginForm, RegisterForm, AgentForm, ExpenseForm, FollowupForm, SalaryAdvanceForm
from utils import export_to_pdf
from datetime import datetime, date
import io
from collections import defaultdict
from functools import wraps
import csv  # Pour export CSV

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

# Route racine
@app.route('/')
def index():
    return redirect(url_for('login'))

# ==================== AUTH ====================
@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegisterForm()
    is_manager = request.args.get('is_manager', False)
    if form.validate_on_submit():
        if not is_manager and form.super_pass.data != Config.SUPER_PASSWORD:
            flash('Super mot de passe incorrect !', 'danger')
            return render_template('auth/register.html', form=form)
        if is_manager:
            bakery_id = session['bakery_id']
            user = User(username=form.username.data, password=form.password.data, role='manager', bakery_id_manager=bakery_id)
        else:
            bakery = Bakery(name=form.bakery_name.data)
            db.session.add(bakery)
            db.session.commit()
            user = User(username=form.username.data, password=form.password.data, role='owner', bakery_id=bakery.id)
        db.session.add(user)
        db.session.commit()
        flash('Compte créé avec succès !', 'success')
        return redirect(url_for('login') if not is_manager else url_for('dashboard'))
    return render_template('auth/register.html', form=form, is_manager=is_manager)

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        role = request.form.get('role')
        if not role or role not in ['owner', 'manager']:
            flash('Veuillez choisir un rôle valide !', 'danger')
            return render_template('auth/login.html', form=form)
        
        bakery = Bakery.query.filter_by(name=form.bakery_name.data).first()
        if not bakery:
            flash('Boulangerie introuvable !', 'danger')
            return render_template('auth/login.html', form=form)
        
        user = None
        if role == 'owner':
            user = User.query.filter_by(username=form.username.data, password=form.password.data, bakery_id=bakery.id, role='owner').first()
        elif role == 'manager':
            user = User.query.filter_by(username=form.username.data, password=form.password.data, bakery_id_manager=bakery.id, role='manager').first()
        
        if user:
            session['user_id'] = user.id
            session['bakery_id'] = bakery.id
            session['role'] = user.role
            session['bakery_name'] = bakery.name
            flash('Connexion réussie !', 'success')
            return redirect(url_for('dashboard' if user.role == 'owner' else 'agent'))
        flash('Identifiants incorrects !', 'danger')
    return render_template('auth/login.html', form=form)

@app.route('/logout')
def logout():
    session.clear()
    flash('Déconnexion réussie.', 'info')
    return redirect(url_for('login'))

# Middleware
def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated

def owner_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        user = User.query.get(session['user_id'])
        if user.role != 'owner':
            flash('Accès réservé au propriétaire !', 'danger')
            return redirect(url_for('agent'))
        return f(*args, **kwargs)
    return decorated

# Route Ajouter Gestionnaire
@app.route('/add_manager', methods=['GET', 'POST'])
@owner_required
def add_manager():
    bakery_id = session['bakery_id']
    form = RegisterForm()
    form.bakery_name.data = session['bakery_name']
    if form.validate_on_submit():
        user = User(username=form.username.data, password=form.password.data, role='manager', bakery_id_manager=bakery_id)
        db.session.add(user)
        db.session.commit()
        flash('Gestionnaire ajouté !', 'success')
        return redirect(url_for('dashboard'))
    return render_template('auth/register.html', form=form, is_manager=True)

# ==================== PAGES ====================

# Page Agent
@app.route('/agent', methods=['GET', 'POST'])
@login_required
def agent():
    bakery_id = session['bakery_id']
    form = AgentForm()
    agents = Agent.query.filter_by(bakery_id=bakery_id).all()
    
    if form.validate_on_submit():
        agent = Agent(full_name=form.full_name.data, address=form.address.data, phone=form.phone.data, bakery_id=bakery_id)
        db.session.add(agent)
        db.session.commit()
        flash('Agent ajouté !', 'success')
        return redirect(url_for('agent'))
    
    if request.method == 'POST' and 'delete' in request.form:
        agent = Agent.query.get(request.form['agent_id'])
        if agent and agent.bakery_id == bakery_id:
            db.session.delete(agent)
            db.session.commit()
            flash('Agent supprimé !', 'info')
    
    return render_template('agent.html', form=form, agents=agents)

# Page Dépenses
@app.route('/depense', methods=['GET', 'POST'])
@login_required
def depense():
    bakery_id = session['bakery_id']
    form = ExpenseForm()
    
    query = Expense.query.filter_by(bakery_id=bakery_id).order_by(Expense.date.desc())
    
    selected_date = request.args.get('date')
    selected_month = request.args.get('month')
    
    if selected_date:
        query = query.filter(Expense.date == selected_date)
        period_sum = db.session.query(db.func.sum(Expense.amount)).filter_by(bakery_id=bakery_id, date=selected_date).scalar() or 0
        period_label = datetime.strptime(selected_date, '%Y-%m-%d').strftime('%d/%m/%Y')
    elif selected_month:
        query = query.filter(db.func.date_format(Expense.date, '%Y-%m') == selected_month)
        period_sum = db.session.query(db.func.sum(Expense.amount)).filter_by(bakery_id=bakery_id).filter(db.func.date_format(Expense.date, '%Y-%m') == selected_month).scalar() or 0
        month_obj = datetime.strptime(selected_month + '-01', '%Y-%m-%d')
        period_label = month_obj.strftime('%m/%Y')
    else:
        period_sum = db.session.query(db.func.sum(Expense.amount)).filter_by(bakery_id=bakery_id).scalar() or 0
        period_label = "totales"
    
    expenses = query.all()

    if form.validate_on_submit():
        expense = Expense(name=form.name.data, amount=form.amount.data, date=form.date.data, bakery_id=bakery_id)
        db.session.add(expense)
        db.session.commit()
        flash('Dépense ajoutée !', 'success')
        return redirect(request.url)

    if request.method == 'POST' and 'delete' in request.form:
        exp = Expense.query.get(request.form['expense_id'])
        if exp and exp.bakery_id == bakery_id:
            db.session.delete(exp)
            db.session.commit()
            flash('Dépense supprimée !', 'info')
        return redirect(request.url)

    # Export PDF
    if request.args.get('export') == 'pdf':
        pdf_data = [{'Date': e.date.strftime('%d/%m/%Y'), 'Nom': e.name, 'Montant': f"{e.amount:,} FCFA"} for e in expenses]
        pdf = export_to_pdf(pdf_data, f'Dépenses {period_label}')
        return send_file(io.BytesIO(pdf), as_attachment=True, download_name=f'depenses_{date.today().strftime("%Y%m%d")}.pdf', mimetype='application/pdf')

    # Export CSV
    if request.args.get('export') == 'csv':
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(['Date', 'Nom', 'Montant (FCFA)'])
        for e in expenses:
            writer.writerow([e.date.strftime('%d/%m/%Y'), e.name, e.amount])
        output.seek(0)
        return send_file(io.BytesIO(output.getvalue().encode('utf-8')),
            as_attachment=True,
            download_name=f'depenses_{date.today().strftime("%Y%m%d")}.csv',
            mimetype='text/csv'
        )

    return render_template('depense.html',
                           form=form,
                           expenses=expenses,
                           period_sum=period_sum,
                           period_label=period_label,
                           selected_date=selected_date,
                           selected_month=selected_month)

# Page Absence
@app.route('/absence', methods=['GET', 'POST'])
@login_required
def absence():
    bakery_id = session['bakery_id']
    agents = Agent.query.filter_by(bakery_id=bakery_id).order_by(Agent.full_name).all()

    # === 1. Enregistrer les absences du jour ===
    if request.method == 'POST':
        today = date.today()
        for agent in agents:
            if request.form.get(f'absent_{agent.id}'):
                if not Absence.query.filter_by(agent_id=agent.id, date=today).first():
                    db.session.add(Absence(agent_id=agent.id, date=today))
        db.session.commit()
        flash('Absences du jour enregistrées !', 'success')

    # === 2. Récapitulatif par mois ===
    selected_month = request.args.get('month')  # Format YYYY-MM

    # Liste des mois disponibles (pour le sélecteur)
    months_query = db.session.query(db.func.date_format(Absence.date, '%Y-%m')).distinct() \
        .join(Agent).filter(Agent.bakery_id == bakery_id).order_by(db.desc(db.func.date_format(Absence.date, '%Y-%m')))
    available_months = [row[0] for row in months_query.all()]

    # Détail des absences par agent
    query = db.session.query(
        Agent.full_name,
        db.func.count(Absence.id).label('count'),
        db.func.group_concat(db.func.date_format(Absence.date, '%d/%m/%Y')).label('dates')
    ).join(Absence, Absence.agent_id == Agent.id, isouter=True) \
     .filter(Agent.bakery_id == bakery_id)

    if selected_month:
        query = query.filter(db.func.date_format(Absence.date, '%Y-%m') == selected_month)

    query = query.group_by(Agent.id).order_by(Agent.full_name)

    results = query.all()

    absences_detail = []
    for full_name, count, dates_str in results:
        dates_list = sorted([d.strip() for d in (dates_str.split(',') if dates_str else [])])
        absences_detail.append({
            'agent_name': full_name,
            'count': count or 0,
            'dates': dates_list
        })

    # === Export PDF ===
    if request.args.get('export') == 'pdf':
        data = []
        for item in absences_detail:
            dates_str = ', '.join(item['dates']) if item['dates'] else 'Aucune'
            data.append({
                'Agent': item['agent_name'],
                'Nombre': str(item['count']),
                'Dates': dates_str
            })
        pdf = export_to_pdf(data, f'Absences {selected_month.replace("-", "/") if selected_month else "Toutes"}')
        return send_file(io.BytesIO(pdf), as_attachment=True,
                         download_name=f'absences_{selected_month or "toutes"}.pdf', mimetype='application/pdf')

    return render_template('absence.html',
                           agents=agents,
                           current_date=date.today().strftime('%d/%m/%Y'),
                           absences_detail=absences_detail,
                           available_months=available_months,
                           selected_month=selected_month)

@app.route('/avance', methods=['GET', 'POST'])
@login_required
def avance():
    bakery_id = session['bakery_id']
    agents = Agent.query.filter_by(bakery_id=bakery_id).order_by(Agent.full_name).all()

    # === Ajout d'avance ===
    if request.method == 'POST' and 'add' in request.form:
        agent_id = int(request.form['agent_id'])
        amount = float(request.form['amount'])
        date_str = request.form['date']
        date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
        db.session.add(SalaryAdvance(agent_id=agent_id, amount=amount, date=date_obj, bakery_id=bakery_id))
        db.session.commit()
        flash('Avance ajoutée !', 'success')
        return redirect(url_for('avance') + (f"?month={date_obj.strftime('%Y-%m')}" if request.args.get('month') else ""))

    # === Suppression ===
    if request.method == 'POST' and 'delete' in request.form:
        adv = SalaryAdvance.query.get(request.form['adv_id'])
        if adv and adv.bakery_id == bakery_id:
            db.session.delete(adv)
            db.session.commit()
            flash('Avance supprimée !', 'info')
        return redirect(request.url)

    # === Filtre par mois ===
    selected_month = request.args.get('month')  # Format YYYY-MM

    # Liste des mois disponibles
    months_query = db.session.query(db.func.date_format(SalaryAdvance.date, '%Y-%m')).distinct() \
        .filter_by(bakery_id=bakery_id).order_by(db.desc(db.func.date_format(SalaryAdvance.date, '%Y-%m')))
    available_months = [row[0] for row in months_query.all()]

    # Requête avec filtre
    query = SalaryAdvance.query.filter_by(bakery_id=bakery_id).order_by(SalaryAdvance.date.desc())
    if selected_month:
        query = query.filter(db.func.date_format(SalaryAdvance.date, '%Y-%m') == selected_month)

    advances_raw = query.all()

    # Préparation des données avec nom d'agent
    advances = []
    for a in advances_raw:
        agent = Agent.query.get(a.agent_id)
        advances.append({
            'id': a.id,
            'agent_name': agent.full_name if agent else 'Inconnu',
            'amount': a.amount,
            'date': a.date
        })

    # Somme totale (du mois ou globale)
    total_query = db.session.query(db.func.sum(SalaryAdvance.amount)).filter_by(bakery_id=bakery_id)
    if selected_month:
        total_query = total_query.filter(db.func.date_format(SalaryAdvance.date, '%Y-%m') == selected_month)
    total_advances = total_query.scalar() or 0

    # === Export PDF ===
    if request.args.get('export') == 'pdf':
        data = [{'Date': a['date'].strftime('%d/%m/%Y'), 'Agent': a['agent_name'], 'Montant': f"{a['amount']} FCFA"} for a in advances]
        title = f"Avances de Salaire - {selected_month.replace('-', '/') if selected_month else 'Toutes'}"
        pdf = export_to_pdf(data, title)
        return send_file(io.BytesIO(pdf), as_attachment=True,
                         download_name=f'avances_{selected_month or "toutes"}.pdf', mimetype='application/pdf')

    # === Export CSV ===
    if request.args.get('export') == 'csv':
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(['Date', 'Agent', 'Montant (FCFA)'])
        for a in advances:
            writer.writerow([a['date'].strftime('%d/%m/%Y'), a['agent_name'], a['amount']])
        output.seek(0)
        return send_file(io.BytesIO(output.getvalue().encode('utf-8')),
                         as_attachment=True,
                         download_name=f'avances_{selected_month or "toutes"}.csv',
                         mimetype='text/csv')

    return render_template('avance.html',
                           agents=agents,
                           advances=advances,
                           total_advances=total_advances,
                           available_months=available_months,
                           selected_month=selected_month,
                           today=date.today().strftime('%Y-%m-%d'))

@app.route('/suivi', methods=['GET', 'POST'])
@login_required
def suivi():
    bakery_id = session['bakery_id']
    agents = Agent.query.filter_by(bakery_id=bakery_id).order_by(Agent.full_name).all()
    form = FollowupForm()
    form.agent_id.choices = [(0, 'Choisir un agent')] + [(a.id, a.full_name) for a in agents]

    # === ENREGISTREMENT (Ajout ou Modification) ===
    if request.method == 'POST' and ('edit_id' in request.form or 'agent_id' in request.form):
        edit_id = request.form.get('edit_id', '').strip()

        # Récupérer ou créer l'objet Followup
        if edit_id:
            followup = Followup.query.get_or_404(edit_id)
            if followup.bakery_id != bakery_id:
                flash('Accès refusé.', 'danger')
                return redirect(url_for('suivi'))
        else:
            followup = Followup()

        # === Récupération des données du formulaire ===
        try:
            pain500_matin = int(request.form.get('pain500_matin', 0))
            pain500_soir = int(request.form.get('pain500_soir', 0))
            retour500 = int(request.form.get('retour500', 0))
            pain1k_matin = int(request.form.get('pain1k_matin', 0))
            pain1k_soir = int(request.form.get('pain1k_soir', 0))
            retour1k = int(request.form.get('retour1k', 0))
            ration_amount = int(request.form.get('ration_amount', 0))
            ration_source = request.form.get('ration_source', '500')
            prix_unit500 = float(request.form.get('prix_unit500', 0))
            prix_unit1k = float(request.form.get('prix_unit1k', 0))
            avance = float(request.form.get('avance', 0))
            agent_id = int(request.form['agent_id'])
            date_str = request.form['date']
            date_obj = datetime.strptime(date_str, '%Y-%m-%d').date()
        except ValueError:
            flash('Données invalides.', 'danger')
            return redirect(url_for('suivi'))

        # === Calculs ===
        total500 = pain500_matin + pain500_soir - retour500
        total1k = pain1k_matin + pain1k_soir - retour1k

        # Déduire la ration
        if ration_source == '500':
            total500 = max(0, total500 - ration_amount)
        else:
            total1k = max(0, total1k - ration_amount)

        prix_vente_total = total500 * prix_unit500 + total1k * prix_unit1k
        relica_amount = max(0, prix_vente_total - avance)

        # === Mise à jour des champs ===
        followup.agent_id = agent_id
        followup.date = date_obj
        followup.pain500_matin = pain500_matin
        followup.pain500_soir = pain500_soir
        followup.retour500 = retour500
        followup.pain1k_matin = pain1k_matin
        followup.pain1k_soir = pain1k_soir
        followup.retour1k = retour1k
        followup.ration_source = ration_source
        followup.ration_amount = ration_amount
        followup.prix_unit500 = prix_unit500
        followup.prix_unit1k = prix_unit1k
        followup.avance = avance
        followup.total_vendu500 = total500
        followup.total_vendu1k = total1k
        followup.prix_vente_total = prix_vente_total
        followup.relica = relica_amount
        followup.bakery_id = bakery_id

        if not edit_id:
            db.session.add(followup)
        db.session.commit()

        # === Gestion de la Relica (créer ou mettre à jour) ===
        relica = Relica.query.filter_by(agent_id=agent_id, date=date_obj, bakery_id=bakery_id).first()
        if relica_amount > 0:
            if relica:
                relica.amount = relica_amount
                relica.remaining = relica_amount + (relica.remaining - relica.amount)  # Ajuste le restant
            else:
                relica = Relica(agent_id=agent_id, date=date_obj, amount=relica_amount, remaining=relica_amount, bakery_id=bakery_id)
                db.session.add(relica)
        else:
            if relica:
                db.session.delete(relica)

        db.session.commit()

        action = "modifié" if edit_id else "ajouté"
        flash(f'Suivi {action} avec succès !', 'success')
        return redirect(url_for('suivi'))

    # === SUPPRESSION ===
    if request.method == 'POST' and 'delete' in request.form:
        followup_id = request.form['followup_id']
        followup = Followup.query.get_or_404(followup_id)
        if followup.bakery_id != bakery_id:
            flash('Accès refusé.', 'danger')
        else:
            # Supprimer aussi la relica associée
            relica = Relica.query.filter_by(agent_id=followup.agent_id, date=followup.date, bakery_id=bakery_id).first()
            if relica:
                db.session.delete(relica)
            db.session.delete(followup)
            db.session.commit()
            flash('Suivi supprimé.', 'info')
        return redirect(url_for('suivi'))

    # === LISTE DES SUIVIS ===
    followups_query = Followup.query.filter_by(bakery_id=bakery_id).order_by(Followup.date.desc(), Followup.id.desc()).all()
    followups = []
    for f in followups_query:
        agent = Agent.query.get(f.agent_id)
        followups.append({
            'id': f.id,
            'agent_id': f.agent_id,
            'agent_name': agent.full_name if agent else 'Inconnu',
            'date': f.date,
            'pain500_matin': f.pain500_matin,
            'pain500_soir': f.pain500_soir,
            'retour500': f.retour500,
            'pain1k_matin': f.pain1k_matin,
            'pain1k_soir': f.pain1k_soir,
            'retour1k': f.retour1k,
            'ration_source': f.ration_source,
            'ration_amount': f.ration_amount,
            'prix_unit500': f.prix_unit500,
            'prix_unit1k': f.prix_unit1k,
            'total_vendu500': f.total_vendu500,
            'total_vendu1k': f.total_vendu1k,
            'prix_vente_total': f.prix_vente_total,
            'avance': f.avance,
            'relica': f.relica
        })

    return render_template('suivi.html',
                           form=form,
                           agents=agents,
                           followups=followups)
# Page Relicas
@app.route('/relicas', methods=['GET', 'POST'])
@login_required
def relicas():
    bakery_id = session['bakery_id']
    relicas_query = Relica.query.filter_by(bakery_id=bakery_id).order_by(Relica.date.desc()).all()
    
    relicas = []
    for r in relicas_query:
        agent = Agent.query.get(r.agent_id)
        relicas.append({
            'id': r.id,
            'agent_name': agent.full_name if agent else 'Agent inconnu',
            'date': r.date,
            'amount': r.amount,
            'remaining': r.remaining
        })
    
    if request.method == 'POST':
        rel_id = request.form['rel_id']
        rel = Relica.query.get(rel_id)
        if rel and rel.bakery_id == bakery_id:
            if 'avance_relica' in request.form:
                adv_amount = float(request.form.get('avance_amount', 0))
                if adv_amount > 0 and adv_amount <= rel.remaining:
                    rel.remaining -= adv_amount
                    followup = Followup.query.filter_by(agent_id=rel.agent_id, date=rel.date, bakery_id=bakery_id).first()
                    if followup:
                        followup.avance += adv_amount
                    db.session.commit()
                    flash(f'Avance de {adv_amount} FCFA appliquée !', 'success')
                else:
                    flash('Montant invalide !', 'danger')
            elif 'complete' in request.form:
                remaining = rel.remaining
                rel.remaining = 0
                followup = Followup.query.filter_by(agent_id=rel.agent_id, date=rel.date, bakery_id=bakery_id).first()
                if followup:
                    followup.avance += remaining
                    followup.relica = 0
                db.session.commit()
                flash('Relica marquée comme totalement réglée !', 'success')
        return redirect(url_for('relicas'))
    
    # Export PDF
    if request.args.get('export') == 'pdf':
        pdf_data = [{'Agent': r['agent_name'], 'Date': r['date'].strftime('%d/%m/%Y'), 
                     'Initial': f"{r['amount']} FCFA", 'Restant': f"{r['remaining']} FCFA",
                     'Statut': 'Réglée' if r['remaining'] <= 0 else 'En cours'} for r in relicas]
        pdf = export_to_pdf(pdf_data, 'Historique Relicas')
        return send_file(io.BytesIO(pdf), as_attachment=True, download_name='historique_relicas.pdf', mimetype='application/pdf')
    
    return render_template('relicas.html', relicas=relicas)

# Page Dashboard (CORRIGÉE - return ajouté)
@app.route('/dashboard')
@owner_required
def dashboard():
    bakery_id = session['bakery_id']
    selected_date_str = request.args.get('date', date.today().isoformat())
    selected_date = datetime.strptime(selected_date_str, '%Y-%m-%d').date()
    selected_month = request.args.get('month', date.today().strftime('%Y-%m'))
    
    # Pour le jour
    total500 = db.session.query(db.func.sum(Followup.total_vendu500)).filter_by(bakery_id=bakery_id).filter(Followup.date == selected_date).scalar() or 0
    total1k = db.session.query(db.func.sum(Followup.total_vendu1k)).filter_by(bakery_id=bakery_id).filter(Followup.date == selected_date).scalar() or 0
    total_rations = db.session.query(db.func.sum(Followup.ration_amount)).filter_by(bakery_id=bakery_id).filter(Followup.date == selected_date).scalar() or 0
    total_ventes = db.session.query(db.func.sum(Followup.prix_vente_total)).filter_by(bakery_id=bakery_id).filter(Followup.date == selected_date).scalar() or 0
    total_depenses = db.session.query(db.func.sum(Expense.amount)).filter_by(bakery_id=bakery_id).filter(Expense.date == selected_date).scalar() or 0
    bilan_jour = total_ventes - total_depenses
    
    # Pour le mois
    monthly_500 = db.session.query(db.func.sum(Followup.total_vendu500)).filter_by(bakery_id=bakery_id).filter(db.func.date_format(Followup.date, '%Y-%m') == selected_month).scalar() or 0
    monthly_1k = db.session.query(db.func.sum(Followup.total_vendu1k)).filter_by(bakery_id=bakery_id).filter(db.func.date_format(Followup.date, '%Y-%m') == selected_month).scalar() or 0
    monthly_ventes = db.session.query(db.func.sum(Followup.prix_vente_total)).filter_by(bakery_id=bakery_id).filter(db.func.date_format(Followup.date, '%Y-%m') == selected_month).scalar() or 0
    monthly_depenses = db.session.query(db.func.sum(Expense.amount)).filter_by(bakery_id=bakery_id).filter(db.func.date_format(Expense.date, '%Y-%m') == selected_month).scalar() or 0
    bilan_mois = monthly_ventes - monthly_depenses
    total_absences_month = db.session.query(db.func.count(Absence.id)).join(Agent).filter(Agent.bakery_id == bakery_id).filter(db.func.date_format(Absence.date, '%Y-%m') == selected_month).scalar() or 0
    
    # Export PDF
    if request.args.get('export') == 'pdf':
        data = [
            {'Métrique': 'Pains 500g Vendus', 'Valeur': total500 if not selected_month else monthly_500},
            {'Métrique': 'Pains 1kg Vendus', 'Valeur': total1k if not selected_month else monthly_1k},
            {'Métrique': 'Rations', 'Valeur': total_rations},
            {'Métrique': 'Bilan (FCFA)', 'Valeur': bilan_jour if not selected_month else bilan_mois},
            {'Métrique': 'Absences', 'Valeur': total_absences_month},
        ]
        pdf = export_to_pdf(data, 'Tableau de Bord')
        return send_file(io.BytesIO(pdf), as_attachment=True, download_name='dashboard.pdf', mimetype='application/pdf')
    
    is_month_view = bool(selected_month)
    return render_template('dashboard.html', 
                           total500=total500,
                           total1k=total1k,
                           total_rations=total_rations,
                           bilan_jour=bilan_jour,
                           total_absences_month=total_absences_month,
                           monthly_500=monthly_500,
                           monthly_1k=monthly_1k,
                           bilan_mois=bilan_mois,
                           selected_date=selected_date_str,
                           selected_month=selected_month,
                           is_month_view=is_month_view)

if __name__ == '__main__':
    app.run(debug=True)