from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, logout_user, current_user, login_required
from datetime import datetime, date
from decimal import Decimal
from werkzeug.security import generate_password_hash, check_password_hash
import logging

logging.basicConfig(level=logging.DEBUG)
logger = logging.getLogger(__name__)

app = Flask(__name__)
app.config['SQLALCHEMY_DATABASE_URI'] = 'mysql+mysqlconnector://root:@localhost/agro_app'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = 'your-secret-key'
db = SQLAlchemy(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'login'

class Project(db.Model):
    __tablename__ = 'projects'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    required_amount = db.Column(db.DECIMAL(15,2), default=0.00)
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    users = db.relationship('User', backref='project', lazy='select', foreign_keys='User.project_id')
    shareholders = db.relationship('Shareholder', backref='project', lazy='select', cascade='all, delete-orphan')
    expenses = db.relationship('Expense', backref='project', lazy='select', cascade='all, delete-orphan')
    products = db.relationship('Product', backref='project', lazy='select', cascade='all, delete-orphan')
    sales = db.relationship('Sale', backref='project', lazy='select', cascade='all, delete-orphan')
    teams = db.relationship('Team', backref='project', lazy='select', cascade='all, delete-orphan')
    activities = db.relationship('Activity', backref='project', lazy='select', cascade='all, delete-orphan')
    monthly_summaries = db.relationship('MonthlySummary', backref='project', lazy='select', cascade='all, delete-orphan')

class User(db.Model, UserMixin):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), nullable=False, unique=True)
    password_hash = db.Column(db.String(255), nullable=False)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    projects_created = db.relationship('Project', backref='creator', lazy='select', foreign_keys=[Project.created_by])

class Shareholder(db.Model):
    __tablename__ = 'shareholders'
    id = db.Column(db.Integer, primary_key=True)
    first_name = db.Column(db.String(50), nullable=False)
    last_name = db.Column(db.String(50), nullable=False)
    address = db.Column(db.String(200))
    phone = db.Column(db.String(20))
    investment = db.Column(db.DECIMAL(15,2), nullable=False)
    gain_percentage = db.Column(db.DECIMAL(5,2), nullable=False)
    gain_amount = db.Column(db.DECIMAL(15,2), nullable=False)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Expense(db.Model):
    __tablename__ = 'expenses'
    id = db.Column(db.Integer, primary_key=True)
    label = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.DECIMAL(15,2), nullable=False)
    total_price = db.Column(db.DECIMAL(15,2), nullable=False)
    invoice_number = db.Column(db.String(50), nullable=False)
    expense_date = db.Column(db.Date, nullable=False)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (db.UniqueConstraint('invoice_number', 'project_id', name='unique_invoice_project'),)

class Product(db.Model):
    __tablename__ = 'products'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Sale(db.Model):
    __tablename__ = 'sales'
    id = db.Column(db.Integer, primary_key=True)
    client_name = db.Column(db.String(100), nullable=False)
    product_id = db.Column(db.Integer, db.ForeignKey('products.id'), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    unit_price = db.Column(db.DECIMAL(15,2), nullable=False)
    total_price = db.Column(db.DECIMAL(15,2), nullable=False)
    invoice_number = db.Column(db.String(50), nullable=False)
    sale_date = db.Column(db.Date, nullable=False)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    product = db.relationship('Product', lazy='select')
    __table_args__ = (db.UniqueConstraint('invoice_number', 'project_id', name='unique_invoice_project'),)

class Team(db.Model):
    __tablename__ = 'teams'
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False, unique=True)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    members = db.relationship('TeamMember', backref='team', lazy='select', cascade='all, delete-orphan')
    activities = db.relationship('Activity', backref='team', lazy='select', cascade='all, delete-orphan')

class TeamMember(db.Model):
    __tablename__ = 'team_members'
    id = db.Column(db.Integer, primary_key=True)
    team_id = db.Column(db.Integer, db.ForeignKey('teams.id'), nullable=False)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20))
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class Activity(db.Model):
    __tablename__ = 'activities'
    id = db.Column(db.Integer, primary_key=True)
    activity_date = db.Column(db.Date, nullable=False)
    activity_time = db.Column(db.Time, nullable=False)
    team_id = db.Column(db.Integer, db.ForeignKey('teams.id'), nullable=False)
    comment = db.Column(db.Text)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class MonthlySummary(db.Model):
    __tablename__ = 'monthly_summary'
    id = db.Column(db.Integer, primary_key=True)
    summary_month = db.Column(db.Integer, nullable=False)
    summary_year = db.Column(db.Integer, nullable=False)
    total_investment = db.Column(db.DECIMAL(15,2), default=0)
    total_gains = db.Column(db.DECIMAL(15,2), default=0)
    total_expenses = db.Column(db.DECIMAL(15,2), default=0)
    total_sales = db.Column(db.DECIMAL(15,2), default=0)
    project_id = db.Column(db.Integer, db.ForeignKey('projects.id'), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    __table_args__ = (db.UniqueConstraint('summary_month', 'summary_year', 'project_id', name='unique_summary'),)

@login_manager.user_loader
def load_user(user_id):
    logger.debug(f"Loading user with ID: {user_id}")
    return User.query.get(int(user_id))

def format_date(date):
    return date.strftime('%d/%m/%Y')

def format_time(time_obj):
    return time_obj.strftime('%H:%M')

def generate_invoice_number(model, date, project_id):
    logger.debug(f"Generating invoice number for model {model.__name__} on date {date} for project {project_id}")
    date_str = date.strftime('%Y%m%d')
    prefix = f"{date_str}-"
    last_entry = model.query.filter_by(project_id=project_id)\
                           .filter(model.invoice_number.like(f'{prefix}%'))\
                           .order_by(model.invoice_number.desc())\
                           .first()
    if last_entry:
        try:
            last_number = int(last_entry.invoice_number.split('-')[-1])
            new_number = last_number + 1
        except (ValueError, IndexError):
            logger.warning(f"Invalid invoice number format for {last_entry.invoice_number}, starting at 1")
            new_number = 1
    else:
        new_number = 1
    invoice_number = f"{prefix}{new_number:03d}"
    while model.query.filter_by(invoice_number=invoice_number, project_id=project_id).first():
        new_number += 1
        invoice_number = f"{prefix}{new_number:03d}"
    logger.debug(f"Generated invoice number: {invoice_number}")
    return invoice_number

def update_monthly_summary(project_id):
    logger.debug(f"Updating monthly summary for project {project_id}")
    current_month = datetime.now().month
    current_year = datetime.now().year
    summary = MonthlySummary.query.filter_by(summary_month=current_month, summary_year=current_year, project_id=project_id).first()
    
    if not summary:
        logger.debug(f"No existing summary found for {current_month}/{current_year}, project {project_id}. Creating new.")
        summary = MonthlySummary(summary_month=current_month, summary_year=current_year, project_id=project_id)
        db.session.add(summary)
    
    summary.total_investment = db.session.query(db.func.sum(Shareholder.investment)).filter_by(project_id=project_id).scalar() or 0
    summary.total_gains = db.session.query(db.func.sum(Shareholder.gain_amount)).filter_by(project_id=project_id).scalar() or 0
    summary.total_expenses = db.session.query(db.func.sum(Expense.total_price)).filter_by(project_id=project_id).scalar() or 0
    summary.total_sales = db.session.query(db.func.sum(Sale.total_price)).filter_by(project_id=project_id).scalar() or 0
    db.session.commit()
    logger.debug(f"Monthly summary updated for project {project_id}")

@app.route('/login', methods=['GET', 'POST'])
def login():
    logger.debug("Accessing login route")
    try:
        if current_user.is_authenticated:
            return redirect(url_for('index'))
        if request.method == 'POST':
            username = request.form['username']
            password = request.form['password']
            project_id = request.form.get('project_id')
            logger.debug(f"Attempting login for username: {username}, project_id: {project_id}")
            user = User.query.filter_by(username=username).first()
            if user and check_password_hash(user.password_hash, password):
                projects = Project.query.filter_by(created_by=user.id).all()
                if not project_id:
                    return render_template('login.html', projects=projects, username=username)
                project = Project.query.filter_by(id=project_id, created_by=user.id).first()
                if not project:
                    flash('Vous n’êtes pas autorisé à accéder à ce projet.', 'danger')
                    logger.warning(f"User {username} attempted to access unauthorized project_id: {project_id}")
                    return render_template('login.html', projects=projects, username=username)
                login_user(user)
                session['project_id'] = int(project_id)
                flash('Connexion réussie !', 'success')
                logger.info(f"User {username} logged in successfully for project {project_id}")
                return redirect(url_for('index'))
            else:
                flash('Nom d’utilisateur ou mot de passe incorrect.', 'danger')
                logger.warning(f"Failed login attempt for username: {username}")
                return render_template('login.html', projects=[], username=username)
        return render_template('login.html', projects=[], username='')
    except Exception as e:
        logger.error(f"Error in login route: {str(e)}")
        flash(f'Erreur lors de la connexion: {str(e)}', 'danger')
        return render_template('login.html', projects=[], username='')

@app.route('/signup', methods=['GET', 'POST'])
def signup():
    logger.debug("Accessing signup route")
    try:
        if current_user.is_authenticated:
            return redirect(url_for('index'))
        if request.method == 'POST':
            username = request.form['username']
            password = request.form['password']
            confirm_password = request.form['confirm_password']
            project_name = request.form['project_name']
            required_amount = Decimal(request.form['required_amount'])
            if password != confirm_password:
                flash('Les mots de passe ne correspondent pas.', 'danger')
                logger.warning("Password confirmation mismatch")
                return render_template('signup.html')
            if User.query.filter_by(username=username).first():
                flash('Ce nom d’utilisateur est déjà pris.', 'danger')
                logger.warning(f"Username {username} already taken")
                return render_template('signup.html')
            with db.session.no_autoflush:
                project = Project(name=project_name, required_amount=required_amount)
                db.session.add(project)
                db.session.flush()
                user = User(username=username, password_hash=generate_password_hash(password), project_id=project.id)
                db.session.add(user)
                db.session.flush()
                project.created_by = user.id
                db.session.commit()
                logger.debug(f"Created user {username} (id={user.id}) and project {project_name} (id={project.id}, created_by={user.id})")
            flash('Inscription réussie ! Veuillez vous connecter.', 'success')
            logger.info(f"User {username} registered with new project {project_name}")
            return redirect(url_for('login'))
        return render_template('signup.html')
    except Exception as e:
        logger.error(f"Error in signup route: {str(e)}")
        flash(f'Erreur lors de l’inscription: {str(e)}', 'danger')
        return render_template('signup.html')

@app.route('/logout')
@login_required
def logout():
    logger.debug("Accessing logout route")
    try:
        logout_user()
        session.pop('project_id', None)
        flash('Vous avez été déconnecté.', 'success')
        logger.info("User logged out successfully")
        return redirect(url_for('login'))
    except Exception as e:
        logger.error(f"Error in logout route: {str(e)}")
        flash(f'Erreur lors de la déconnexion: {str(e)}', 'danger')
        return redirect(url_for('index'))

@app.route('/')
@login_required
def index():
    logger.debug("Accessing index route")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        project = Project.query.get_or_404(project_id)
        total_investment = db.session.query(db.func.sum(Shareholder.investment)).filter_by(project_id=project_id).scalar() or 0
        total_gains = db.session.query(db.func.sum(Shareholder.gain_amount)).filter_by(project_id=project_id).scalar() or 0
        total_expenses = db.session.query(db.func.sum(Expense.total_price)).filter_by(project_id=project_id).scalar() or 0
        total_sales = db.session.query(db.func.sum(Sale.total_price)).filter_by(project_id=project_id).scalar() or 0
        product_count = Product.query.filter_by(project_id=project_id).count()
        sale_count = Sale.query.filter_by(project_id=project_id).count()
        expense_count = Expense.query.filter_by(project_id=project_id).count()
        team_count = Team.query.filter_by(project_id=project_id).count()
        # Récupérer tous les projets créés par l'utilisateur actuel
        user_projects = Project.query.filter_by(created_by=current_user.id).all()
        # Calculer la somme investie pour chaque projet
        projects_with_investment = []
        for proj in user_projects:
            investment = db.session.query(db.func.sum(Shareholder.investment)).filter_by(project_id=proj.id).scalar() or 0
            projects_with_investment.append({
                'id': proj.id,
                'name': proj.name,
                'required_amount': proj.required_amount,
                'total_investment': investment
            })
        logger.debug(f"Totals for project {project_id}: investment={total_investment}, gains={total_gains}, expenses={total_expenses}, sales={total_sales}")
        logger.debug(f"Counts for project {project_id}: products={product_count}, sales={sale_count}, expenses={expense_count}, teams={team_count}")
        logger.debug(f"Projects for user {current_user.id}: {[p.name for p in user_projects]}")
        return render_template('index.html', total_investment=total_investment, total_gains=total_gains,
                              total_expenses=total_expenses, total_sales=total_sales, project=project,
                              product_count=product_count, sale_count=sale_count, expense_count=expense_count,
                              team_count=team_count, required_amount=project.required_amount,
                              user_projects=projects_with_investment)
    except Exception as e:
        logger.error(f"Error in index route: {str(e)}")
        flash(f'Erreur lors du chargement du tableau de bord: {str(e)}', 'danger')
        return render_template('index.html', total_investment=0, total_gains=0, total_expenses=0, total_sales=0,
                              project=None, product_count=0, sale_count=0, expense_count=0, team_count=0, required_amount=0,
                              user_projects=[])

@app.route('/project/add', methods=['GET', 'POST'])
@login_required
def add_project():
    logger.debug("Accessing add_project route")
    try:
        if request.method == 'POST':
            name = request.form['name']
            required_amount = Decimal(request.form['required_amount'])
            if not name:
                flash('Le nom du projet est requis.', 'danger')
                return render_template('add_project.html')
            project = Project(name=name, required_amount=required_amount, created_by=current_user.id)
            db.session.add(project)
            db.session.commit()
            flash('Projet ajouté avec succès!', 'success')
            logger.info(f"Project {name} added by user {current_user.username}")
            return redirect(url_for('index'))
        return render_template('add_project.html')
    except Exception as e:
        logger.error(f"Error in add_project route: {str(e)}")
        flash(f'Erreur lors de l’ajout du projet: {str(e)}', 'danger')
        return render_template('add_project.html')

@app.route('/project/delete/<int:id>')
@login_required
def delete_project(id):
    logger.debug(f"Accessing delete_project route for ID: {id}")
    try:
        project = Project.query.filter_by(id=id, created_by=current_user.id).first_or_404()
        if project.id == session.get('project_id'):
            session.pop('project_id', None)
            flash('Projet actuel supprimé. Veuillez sélectionner un autre projet.', 'info')
            logger.info(f"Current project ID {id} deleted, session cleared")
            db.session.delete(project)
            db.session.commit()
            return redirect(url_for('login'))
        db.session.delete(project)
        db.session.commit()
        flash('Projet supprimé avec succès!', 'success')
        logger.info(f"Project ID {id} deleted by user {current_user.username}")
        return redirect(url_for('index'))
    except Exception as e:
        logger.error(f"Error in delete_project route: {str(e)}")
        flash(f'Erreur lors de la suppression du projet: {str(e)}', 'danger')
        return redirect(url_for('index'))

@app.route('/shareholders')
@login_required
def shareholders():
    logger.debug("Accessing shareholders route")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        phone_filter = request.args.get('phone_filter')
        address_filter = request.args.get('address_filter')
        gain_percentage_filter = request.args.get('gain_percentage_filter')
        investment_filter = request.args.get('investment_filter')

        query = Shareholder.query.filter_by(project_id=project_id)

        if phone_filter:
            query = query.filter(Shareholder.phone.ilike(f'%{phone_filter}%'))
        if address_filter:
            query = query.filter(Shareholder.address.ilike(f'%{address_filter}%'))
        if gain_percentage_filter:
            try:
                gain_percentage = Decimal(gain_percentage_filter)
                query = query.filter(Shareholder.gain_percentage == gain_percentage)
            except (ValueError, Decimal.InvalidOperation):
                flash('Le pourcentage de gain doit être un nombre valide.', 'danger')
        if investment_filter:
            try:
                investment = Decimal(investment_filter)
                query = query.filter(Shareholder.investment == investment)
            except (ValueError, Decimal.InvalidOperation):
                flash('L\'investissement doit être un nombre valide.', 'danger')

        shareholders = query.all()
        total_investment = db.session.query(db.func.sum(Shareholder.investment)).filter_by(project_id=project_id).scalar() or 0
        total_gains = db.session.query(db.func.sum(Shareholder.gain_amount)).filter_by(project_id=project_id).scalar() or 0

        logger.debug(f"Shareholders fetched for project {project_id}: {len(shareholders)}")
        return render_template('shareholders.html', shareholders=shareholders, format_date=format_date,
                              total_investment=total_investment, total_gains=total_gains,
                              phone_filter=phone_filter, address_filter=address_filter,
                              gain_percentage_filter=gain_percentage_filter, investment_filter=investment_filter)
    except Exception as e:
        logger.error(f"Error in shareholders route: {str(e)}")
        flash(f'Erreur lors du chargement des actionnaires: {str(e)}', 'danger')
        return render_template('shareholders.html', shareholders=[], format_date=format_date,
                              total_investment=0, total_gains=0)

@app.route('/shareholder/add', methods=['GET', 'POST'])
@login_required
def add_shareholder():
    logger.debug("Accessing add_shareholder route")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        if request.method == 'POST':
            with db.session.no_autoflush:
                first_name = request.form['first_name']
                last_name = request.form['last_name']
                address = request.form['address']
                phone = request.form['phone']
                investment = Decimal(request.form['investment'])
                gain_percentage = Decimal(request.form['gain_percentage'])
                gain_amount = investment * (gain_percentage / 100)
                shareholder = Shareholder(first_name=first_name, last_name=last_name, address=address,
                                         phone=phone, investment=investment, gain_percentage=gain_percentage,
                                         gain_amount=gain_amount, project_id=project_id)
                db.session.add(shareholder)
                db.session.commit()
            update_monthly_summary(project_id)
            flash('Actionnaire ajouté avec succès!', 'success')
            logger.info(f"Shareholder {first_name} {last_name} added to project {project_id}")
            return redirect(url_for('shareholders'))
        return render_template('add_shareholder.html')
    except Exception as e:
        logger.error(f"Error in add_shareholder route: {str(e)}")
        flash(f'Erreur lors de l’ajout de l’actionnaire: {str(e)}', 'danger')
        return render_template('add_shareholder.html')

@app.route('/shareholder/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_shareholder(id):
    logger.debug(f"Accessing edit_shareholder route for ID: {id}")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        shareholder = Shareholder.query.filter_by(id=id, project_id=project_id).first_or_404()
        if request.method == 'POST':
            with db.session.no_autoflush:
                shareholder.first_name = request.form['first_name']
                shareholder.last_name = request.form['last_name']
                shareholder.address = request.form['address']
                shareholder.phone = request.form['phone']
                shareholder.investment = Decimal(request.form['investment'])
                shareholder.gain_percentage = Decimal(request.form['gain_percentage'])
                shareholder.gain_amount = shareholder.investment * (shareholder.gain_percentage / 100)
                db.session.commit()
            update_monthly_summary(project_id)
            flash('Actionnaire mis à jour avec succès!', 'success')
            logger.info(f"Shareholder ID {id} updated in project {project_id}")
            return redirect(url_for('shareholders'))
        return render_template('edit_shareholder.html', shareholder=shareholder)
    except Exception as e:
        logger.error(f"Error in edit_shareholder route: {str(e)}")
        flash(f'Erreur lors de la mise à jour de l’actionnaire: {str(e)}', 'danger')
        return render_template('edit_shareholder.html', shareholder=shareholder)

@app.route('/shareholder/delete/<int:id>')
@login_required
def delete_shareholder(id):
    logger.debug(f"Accessing delete_shareholder route for ID: {id}")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        shareholder = Shareholder.query.filter_by(id=id, project_id=project_id).first_or_404()
        db.session.delete(shareholder)
        db.session.commit()
        update_monthly_summary(project_id)
        flash('Actionnaire supprimé avec succès!', 'success')
        logger.info(f"Shareholder ID {id} deleted from project {project_id}")
        return redirect(url_for('shareholders'))
    except Exception as e:
        logger.error(f"Error in delete_shareholder route: {str(e)}")
        flash(f'Erreur lors de la suppression de l’actionnaire: {str(e)}', 'danger')
        return redirect(url_for('shareholders'))

@app.route('/expenses')
@login_required
def expenses():
    logger.debug("Accessing expenses route")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        date_filter = request.args.get('date_filter')
        invoice_filter = request.args.get('invoice_filter')
        query = Expense.query.filter_by(project_id=project_id)
        if date_filter:
            query = query.filter(db.func.date(Expense.expense_date) == datetime.strptime(date_filter, '%Y-%m-%d').date())
        if invoice_filter:
            query = query.filter(Expense.invoice_number.ilike(f'%{invoice_filter}%'))
        expenses = query.all()
        return render_template('expenses.html', expenses=expenses, format_date=format_date)
    except Exception as e:
        logger.error(f"Error in expenses route: {str(e)}")
        flash(f'Erreur lors du chargement des dépenses: {str(e)}', 'danger')
        return render_template('expenses.html', expenses=[], format_date=format_date)

@app.route('/expense/add', methods=['GET', 'POST'])
@login_required
def add_expense():
    logger.debug("Accessing add_expense route")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        if request.method == 'POST':
            with db.session.no_autoflush:
                label = request.form['label']
                quantity = int(request.form['quantity'])
                unit_price = Decimal(request.form['unit_price'])
                total_price = quantity * unit_price
                date = datetime.strptime(request.form['date'], '%Y-%m-%d').date()
                invoice_number = generate_invoice_number(Expense, date, project_id)
                expense = Expense(label=label, quantity=quantity, unit_price=unit_price,
                                 total_price=total_price, invoice_number=invoice_number, 
                                 expense_date=date, project_id=project_id)
                db.session.add(expense)
                db.session.commit()
            update_monthly_summary(project_id)
            flash('Dépense ajoutée avec succès!', 'success')
            logger.info(f"Expense added with invoice number: {invoice_number} to project {project_id}")
            return redirect(url_for('expenses'))
        return render_template('add_expense.html')
    except Exception as e:
        logger.error(f"Error in add_expense route: {str(e)}")
        flash(f'Erreur lors de l’ajout de la dépense: {str(e)}', 'danger')
        return render_template('add_expense.html')

@app.route('/expense/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_expense(id):
    logger.debug(f"Accessing edit_expense route for ID: {id}")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        expense = Expense.query.filter_by(id=id, project_id=project_id).first_or_404()
        if request.method == 'POST':
            with db.session.no_autoflush:
                expense.label = request.form['label']
                expense.quantity = int(request.form['quantity'])
                expense.unit_price = Decimal(request.form['unit_price'])
                expense.total_price = expense.quantity * expense.unit_price
                expense.expense_date = datetime.strptime(request.form['date'], '%Y-%m-%d').date()
                db.session.commit()
            update_monthly_summary(project_id)
            flash('Dépense mise à jour avec succès!', 'success')
            logger.info(f"Expense ID {id} updated in project {project_id}")
            return redirect(url_for('expenses'))
        return render_template('edit_expense.html', expense=expense, format_date=format_date)
    except Exception as e:
        logger.error(f"Error in edit_expense route: {str(e)}")
        flash(f'Erreur lors de la mise à jour de la dépense: {str(e)}', 'danger')
        return render_template('edit_expense.html', expense=expense, format_date=format_date)

@app.route('/expense/delete/<int:id>')
@login_required
def delete_expense(id):
    logger.debug(f"Accessing delete_expense route for ID: {id}")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        expense = Expense.query.filter_by(id=id, project_id=project_id).first_or_404()
        db.session.delete(expense)
        db.session.commit()
        update_monthly_summary(project_id)
        flash('Dépense supprimée avec succès!', 'success')
        logger.info(f"Expense ID {id} deleted from project {project_id}")
        return redirect(url_for('expenses'))
    except Exception as e:
        logger.error(f"Error in delete_expense route: {str(e)}")
        flash(f'Erreur lors de la suppression de la dépense: {str(e)}', 'danger')
        return redirect(url_for('expenses'))

@app.route('/expense/invoice/<int:id>')
@login_required
def expense_invoice(id):
    logger.debug(f"Accessing expense_invoice route for ID: {id}")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        expense = Expense.query.filter_by(id=id, project_id=project_id).first_or_404()
        return render_template('invoice_expense.html', expense=expense, format_date=format_date)
    except Exception as e:
        logger.error(f"Error in expense_invoice route: {str(e)}")
        flash(f'Erreur lors du chargement de la facture: {str(e)}', 'danger')
        return redirect(url_for('expenses'))

@app.route('/products')
@login_required
def products():
    logger.debug("Accessing products route")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        products = Product.query.filter_by(project_id=project_id).all()
        return render_template('products.html', products=products)
    except Exception as e:
        logger.error(f"Error in products route: {str(e)}")
        flash(f'Erreur lors du chargement des produits: {str(e)}', 'danger')
        return render_template('products.html', products=[])

@app.route('/product/add', methods=['GET', 'POST'])
@login_required
def add_product():
    logger.debug("Accessing add_product route")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        if request.method == 'POST':
            name = request.form['name']
            description = request.form['description']
            product = Product(name=name, description=description, project_id=project_id)
            db.session.add(product)
            db.session.commit()
            flash('Produit ajouté avec succès!', 'success')
            logger.info(f"Product {name} added to project {project_id}")
            return redirect(url_for('products'))
        return render_template('add_product.html')
    except Exception as e:
        logger.error(f"Error in add_product route: {str(e)}")
        flash(f'Erreur lors de l’ajout du produit: {str(e)}', 'danger')
        return render_template('add_product.html')

@app.route('/product/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_product(id):
    logger.debug(f"Accessing edit_product route for ID: {id}")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        product = Product.query.filter_by(id=id, project_id=project_id).first_or_404()
        if request.method == 'POST':
            product.name = request.form['name']
            product.description = request.form['description']
            db.session.commit()
            flash('Produit mis à jour avec succès!', 'success')
            logger.info(f"Product ID {id} updated in project {project_id}")
            return redirect(url_for('products'))
        return render_template('edit_product.html', product=product)
    except Exception as e:
        logger.error(f"Error in edit_product route: {str(e)}")
        flash(f'Erreur lors de la mise à jour du produit: {str(e)}', 'danger')
        return render_template('edit_product.html', product=product)

@app.route('/product/delete/<int:id>')
@login_required
def delete_product(id):
    logger.debug(f"Accessing delete_product route for ID: {id}")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        product = Product.query.filter_by(id=id, project_id=project_id).first_or_404()
        db.session.delete(product)
        db.session.commit()
        flash('Produit supprimé avec succès!', 'success')
        logger.info(f"Product ID {id} deleted from project {project_id}")
        return redirect(url_for('products'))
    except Exception as e:
        logger.error(f"Error in delete_product route: {str(e)}")
        flash(f'Erreur lors de la suppression du produit: {str(e)}', 'danger')
        return redirect(url_for('products'))

@app.route('/sales')
@login_required
def sales():
    logger.debug("Accessing sales route")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        date_filter = request.args.get('date_filter')
        invoice_filter = request.args.get('invoice_filter')
        query = Sale.query.filter_by(project_id=project_id)
        if date_filter:
            query = query.filter(db.func.date(Sale.sale_date) == datetime.strptime(date_filter, '%Y-%m-%d').date())
        if invoice_filter:
            query = query.filter(Sale.invoice_number.ilike(f'%{invoice_filter}%'))
        sales = query.all()
        return render_template('sales.html', sales=sales, format_date=format_date)
    except Exception as e:
        logger.error(f"Error in sales route: {str(e)}")
        flash(f'Erreur lors du chargement des ventes: {str(e)}', 'danger')
        return render_template('sales.html', sales=[], format_date=format_date)

@app.route('/sale/add', methods=['GET', 'POST'])
@login_required
def add_sale():
    logger.debug("Accessing add_sale route")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        products = Product.query.filter_by(project_id=project_id).all()
        if request.method == 'POST':
            with db.session.no_autoflush:
                client_name = request.form['client_name']
                product_id = request.form['product_id']
                quantity = int(request.form['quantity'])
                unit_price = Decimal(request.form['unit_price'])
                total_price = quantity * unit_price
                date = datetime.strptime(request.form['date'], '%Y-%m-%d').date()
                invoice_number = generate_invoice_number(Sale, date, project_id)
                sale = Sale(client_name=client_name, product_id=product_id, quantity=quantity,
                            unit_price=unit_price, total_price=total_price, invoice_number=invoice_number,
                            sale_date=date, project_id=project_id)
                db.session.add(sale)
                db.session.commit()
            update_monthly_summary(project_id)
            flash('Vente ajoutée avec succès!', 'success')
            logger.info(f"Sale added with invoice number: {invoice_number} to project {project_id}")
            return redirect(url_for('sales'))
        return render_template('add_sale.html', products=products)
    except Exception as e:
        logger.error(f"Error in add_sale route: {str(e)}")
        flash(f'Erreur lors de l’ajout de la vente: {str(e)}', 'danger')
        return render_template('add_sale.html', products=Product.query.filter_by(project_id=project_id).all())

@app.route('/sale/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_sale(id):
    logger.debug(f"Accessing edit_sale route for ID: {id}")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        sale = Sale.query.filter_by(id=id, project_id=project_id).first_or_404()
        products = Product.query.filter_by(project_id=project_id).all()
        if request.method == 'POST':
            with db.session.no_autoflush:
                sale.client_name = request.form['client_name']
                sale.product_id = request.form['product_id']
                sale.quantity = int(request.form['quantity'])
                sale.unit_price = Decimal(request.form['unit_price'])
                sale.total_price = sale.quantity * sale.unit_price
                sale.sale_date = datetime.strptime(request.form['date'], '%Y-%m-%d').date()
                db.session.commit()
            update_monthly_summary(project_id)
            flash('Vente mise à jour avec succès!', 'success')
            logger.info(f"Sale ID {id} updated in project {project_id}")
            return redirect(url_for('sales'))
        return render_template('edit_sale.html', sale=sale, products=products, format_date=format_date)
    except Exception as e:
        logger.error(f"Error in edit_sale route: {str(e)}")
        flash(f'Erreur lors de la mise à jour de la vente: {str(e)}', 'danger')
        return render_template('edit_sale.html', sale=sale, products=Product.query.filter_by(project_id=project_id).all(), format_date=format_date)

@app.route('/sale/delete/<int:id>')
@login_required
def delete_sale(id):
    logger.debug(f"Accessing delete_sale route for ID: {id}")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        sale = Sale.query.filter_by(id=id, project_id=project_id).first_or_404()
        db.session.delete(sale)
        db.session.commit()
        update_monthly_summary(project_id)
        flash('Vente supprimée avec succès!', 'success')
        logger.info(f"Sale ID {id} deleted from project {project_id}")
        return redirect(url_for('sales'))
    except Exception as e:
        logger.error(f"Error in delete_sale route: {str(e)}")
        flash(f'Erreur lors de la suppression de la vente: {str(e)}', 'danger')
        return redirect(url_for('sales'))

@app.route('/sale/invoice/<int:id>')
@login_required
def sale_invoice(id):
    logger.debug(f"Accessing sale_invoice route for ID: {id}")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        sale = Sale.query.filter_by(id=id, project_id=project_id).first_or_404()
        return render_template('invoice_sale.html', sale=sale, format_date=format_date)
    except Exception as e:
        logger.error(f"Error in sale_invoice route: {str(e)}")
        flash(f'Erreur lors du chargement de la facture: {str(e)}', 'danger')
        return redirect(url_for('sales'))

@app.route('/teams')
@login_required
def teams():
    logger.debug("Accessing teams route")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        teams = Team.query.filter_by(project_id=project_id).all()
        logger.debug(f"Teams fetched for project {project_id}: {[team.name for team in teams]}")
        for team in teams:
            logger.debug(f"Team {team.name} (ID: {team.id}) has {len(team.members)} members: {[m.name for m in team.members]}")
        return render_template('teams.html', teams=teams)
    except Exception as e:
        logger.error(f"Error in teams route: {str(e)}")
        flash(f'Erreur lors du chargement des équipes: {str(e)}', 'danger')
        return render_template('teams.html', teams=[])

@app.route('/team/add', methods=['GET', 'POST'])
@login_required
def add_team():
    logger.debug("Accessing add_team route")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        if request.method == 'POST':
            name = request.form['name']
            if not name:
                flash('Le nom de l\'équipe est requis.', 'danger')
                return render_template('add_team.html')
            team = Team(name=name, project_id=project_id)
            db.session.add(team)
            db.session.commit()
            flash('Équipe ajoutée avec succès!', 'success')
            logger.info(f"Team {name} added to project {project_id}")
            return redirect(url_for('teams'))
        return render_template('add_team.html')
    except Exception as e:
        logger.error(f"Error in add_team route: {str(e)}")
        flash(f'Erreur lors de l’ajout de l’équipe: {str(e)}', 'danger')
        return render_template('add_team.html')

@app.route('/team/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_team(id):
    logger.debug(f"Accessing edit_team route for team_id: {id}")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        team = Team.query.filter_by(id=id, project_id=project_id).first_or_404()
        if request.method == 'POST':
            name = request.form['name']
            if not name:
                flash('Le nom de l\'équipe est requis.', 'danger')
                return render_template('edit_team.html', team=team)
            team.name = name
            db.session.commit()
            flash('Équipe mise à jour avec succès!', 'success')
            logger.info(f"Team ID {id} updated: {name} in project {project_id}")
            return redirect(url_for('teams'))
        return render_template('edit_team.html', team=team)
    except Exception as e:
        logger.error(f"Error in edit_team route: {str(e)}")
        flash(f'Erreur lors de la mise à jour de l’équipe: {str(e)}', 'danger')
        return render_template('edit_team.html', team=team)

@app.route('/team/delete/<int:id>')
@login_required
def delete_team(id):
    logger.debug(f"Accessing delete_team route for team_id: {id}")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        team = Team.query.filter_by(id=id, project_id=project_id).first_or_404()
        db.session.delete(team)
        db.session.commit()
        flash('Équipe supprimée avec succès!', 'success')
        logger.info(f"Team ID {id} deleted from project {project_id}")
        return redirect(url_for('teams'))
    except Exception as e:
        logger.error(f"Error in delete_team route: {str(e)}")
        flash(f'Erreur lors de la suppression de l’équipe: {str(e)}', 'danger')
        return redirect(url_for('teams'))

@app.route('/team/<int:id>/members')
@login_required
def team_members(id):
    logger.debug(f"Accessing team_members route for team_id: {id}")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        team = Team.query.filter_by(id=id, project_id=project_id).first_or_404()
        members = team.members
        logger.debug(f"Team {team.name} (ID: {id}) members in project {project_id}: {[m.name for m in members]}")
        return render_template('team_members.html', team=team, members=members)
    except Exception as e:
        logger.error(f"Error in team_members route: {str(e)}")
        flash(f'Erreur lors du chargement des membres: {str(e)}', 'danger')
        return render_template('team_members.html', team=team, members=[])

@app.route('/team/<int:id>/member/add', methods=['GET', 'POST'])
@login_required
def add_team_member(id):
    logger.debug(f"Accessing add_team_member route for team_id: {id}")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        team = Team.query.filter_by(id=id, project_id=project_id).first_or_404()
        if request.method == 'POST':
            name = request.form['name']
            phone = request.form['phone']
            if not name:
                flash('Le nom du membre est requis.', 'danger')
                return render_template('add_team_member.html', team=team)
            member = TeamMember(team_id=team.id, name=name, phone=phone, project_id=project_id)
            db.session.add(member)
            db.session.commit()
            flash('Membre ajouté avec succès!', 'success')
            logger.info(f"Team member {name} added to team ID {id} in project {project_id}")
            return redirect(url_for('team_members', id=team.id))
        return render_template('add_team_member.html', team=team)
    except Exception as e:
        logger.error(f"Error in add_team_member route: {str(e)}")
        flash(f'Erreur lors de l’ajout du membre: {str(e)}', 'danger')
        return render_template('add_team_member.html', team=team)

@app.route('/team/member/delete/<int:id>')
@login_required
def delete_team_member(id):
    logger.debug(f"Accessing delete_team_member route for member_id: {id}")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        member = TeamMember.query.filter_by(id=id, project_id=project_id).first_or_404()
        team_id = member.team_id
        db.session.delete(member)
        db.session.commit()
        flash('Membre supprimé avec succès!', 'success')
        logger.info(f"Team member ID {id} deleted from project {project_id}")
        return redirect(url_for('team_members', id=team_id))
    except Exception as e:
        logger.error(f"Error in delete_team_member route: {str(e)}")
        flash(f'Erreur lors de la suppression du membre: {str(e)}', 'danger')
        return redirect(url_for('teams'))

@app.route('/activities')
@login_required
def activities():
    logger.debug("Accessing activities route")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        team_filter = request.args.get('team_filter')
        query = Activity.query.filter_by(project_id=project_id)
        if team_filter:
            query = query.join(Team).filter(Team.name.ilike(f'%{team_filter}%'), Team.project_id==project_id)
        activities = query.all()
        return render_template('activities.html', activities=activities, format_date=format_date, format_time=format_time)
    except Exception as e:
        logger.error(f"Error in activities route: {str(e)}")
        flash(f'Erreur lors du chargement des activités: {str(e)}', 'danger')
        return render_template('activities.html', activities=[], format_date=format_date, format_time=format_time)

@app.route('/activity/add', methods=['GET', 'POST'])
@login_required
def add_activity():
    logger.debug("Accessing add_activity route")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        teams = Team.query.filter_by(project_id=project_id).all()
        if request.method == 'POST':
            date = datetime.strptime(request.form['date'], '%Y-%m-%d').date()
            time = datetime.strptime(request.form['time'], '%H:%M').time()
            team_id = request.form['team_id']
            comment = request.form['comment']
            activity = Activity(activity_date=date, activity_time=time, team_id=team_id, comment=comment, project_id=project_id)
            db.session.add(activity)
            db.session.commit()
            flash('Activité ajoutée avec succès!', 'success')
            logger.info(f"Activity added to project {project_id}")
            return redirect(url_for('activities'))
        return render_template('add_activity.html', teams=teams)
    except Exception as e:
        logger.error(f"Error in add_activity route: {str(e)}")
        flash(f'Erreur lors de l’ajout de l’activité: {str(e)}', 'danger')
        return render_template('add_activity.html', teams=Team.query.filter_by(project_id=project_id).all())

@app.route('/activity/edit/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_activity(id):
    logger.debug(f"Accessing edit_activity route for ID: {id}")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        activity = Activity.query.filter_by(id=id, project_id=project_id).first_or_404()
        teams = Team.query.filter_by(project_id=project_id).all()
        if request.method == 'POST':
            activity.activity_date = datetime.strptime(request.form['date'], '%Y-%m-%d').date()
            activity.activity_time = datetime.strptime(request.form['time'], '%H:%M').time()
            activity.team_id = request.form['team_id']
            activity.comment = request.form['comment']
            db.session.commit()
            flash('Activité mise à jour avec succès!', 'success')
            logger.info(f"Activity ID {id} updated in project {project_id}")
            return redirect(url_for('activities'))
        return render_template('edit_activity.html', activity=activity, teams=teams, format_date=format_date, format_time=format_time)
    except Exception as e:
        logger.error(f"Error in edit_activity route: {str(e)}")
        flash(f'Erreur lors de la mise à jour de l’activité: {str(e)}', 'danger')
        return render_template('edit_activity.html', activity=activity, teams=Team.query.filter_by(project_id=project_id).all(), format_date=format_date, format_time=format_time)

@app.route('/activity/delete/<int:id>')
@login_required
def delete_activity(id):
    logger.debug(f"Accessing delete_activity route for ID: {id}")
    try:
        project_id = session.get('project_id')
        if not project_id:
            flash('Aucun projet sélectionné.', 'danger')
            return redirect(url_for('login'))
        activity = Activity.query.filter_by(id=id, project_id=project_id).first_or_404()
        db.session.delete(activity)
        db.session.commit()
        flash('Activité supprimée avec succès!', 'success')
        logger.info(f"Activity ID {id} deleted from project {project_id}")
        return redirect(url_for('activities'))
    except Exception as e:
        logger.error(f"Error in delete_activity route: {str(e)}")
        flash(f'Erreur lors de la suppression de l’activité: {str(e)}', 'danger')
        return redirect(url_for('activities'))

if __name__ == '__main__':
    with app.app_context():
        logger.debug("Creating database tables")
        try:
            db.create_all()
            logger.debug("Database tables created successfully")
            if not User.query.first():
                default_project = Project(name='Projet par défaut', required_amount=0.00)
                db.session.add(default_project)
                db.session.flush()
                default_user = User(
                    username='admin',
                    password_hash=generate_password_hash('admin123'),
                    project_id=default_project.id
                )
                db.session.add(default_user)
                db.session.flush()
                default_project.created_by = default_user.id
                db.session.commit()
                logger.info("Default admin user and project created")
        except Exception as e:
            logger.error(f"Error creating database: {str(e)}")
    app.run(debug=True)