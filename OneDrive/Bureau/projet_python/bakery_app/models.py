from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class Bakery(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    owners = db.relationship('User', foreign_keys='[User.bakery_id]', backref='bakery', lazy=True)
    managers = db.relationship('User', foreign_keys='[User.bakery_id_manager]', backref='bakery_manager', lazy=True)
    agents = db.relationship('Agent', backref='bakery', lazy=True)
    # Autres relations...

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(50), unique=True, nullable=False)
    password = db.Column(db.String(128), nullable=False)  # Stocké en clair
    role = db.Column(db.String(20), default='manager')  # 'owner' ou 'manager'
    bakery_id = db.Column(db.Integer, db.ForeignKey('bakery.id'))
    bakery_id_manager = db.Column(db.Integer, db.ForeignKey('bakery.id'))  # Pour manager

class Agent(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    address = db.Column(db.String(200))
    phone = db.Column(db.String(20))
    bakery_id = db.Column(db.Integer, db.ForeignKey('bakery.id'), nullable=False)

class Expense(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.Date, default=datetime.utcnow)
    bakery_id = db.Column(db.Integer, db.ForeignKey('bakery.id'), nullable=False)

class Absence(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    agent_id = db.Column(db.Integer, db.ForeignKey('agent.id'), nullable=False)
    date = db.Column(db.Date, default=datetime.utcnow)

class SalaryAdvance(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    agent_id = db.Column(db.Integer, db.ForeignKey('agent.id'), nullable=False)
    amount = db.Column(db.Float, nullable=False)
    date = db.Column(db.Date, default=datetime.utcnow)
    bakery_id = db.Column(db.Integer, db.ForeignKey('bakery.id'), nullable=False)

class Followup(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    agent_id = db.Column(db.Integer, db.ForeignKey('agent.id'), nullable=False)
    date = db.Column(db.Date, default=datetime.utcnow)
    pain500_matin = db.Column(db.Integer, default=0)
    pain500_soir = db.Column(db.Integer, default=0)
    pain1k_matin = db.Column(db.Integer, default=0)
    pain1k_soir = db.Column(db.Integer, default=0)
    retour500 = db.Column(db.Integer, default=0)
    retour1k = db.Column(db.Integer, default=0)
    ration_source = db.Column(db.String(10), default='500')  # '500' ou '1k'
    ration_amount = db.Column(db.Integer, default=0)
    prix_unit500 = db.Column(db.Float, default=0)
    prix_unit1k = db.Column(db.Float, default=0)
    avance = db.Column(db.Float, default=0)
    relica = db.Column(db.Float, default=0)  # Calculé auto
    total_vendu500 = db.Column(db.Integer)  # Calculé
    total_vendu1k = db.Column(db.Integer)   # Calculé
    prix_vente_total = db.Column(db.Float)  # Calculé
    bakery_id = db.Column(db.Integer, db.ForeignKey('bakery.id'), nullable=False)

class Relica(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    agent_id = db.Column(db.Integer, db.ForeignKey('agent.id'), nullable=False)
    date = db.Column(db.Date, default=datetime.utcnow)
    amount = db.Column(db.Float, nullable=False)
    remaining = db.Column(db.Float, default=0)
    bakery_id = db.Column(db.Integer, db.ForeignKey('bakery.id'), nullable=False)