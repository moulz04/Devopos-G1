from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, FloatField, IntegerField, SelectField, DateField
from wtforms.validators import DataRequired, Length, NumberRange, Optional
from datetime import datetime

class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    bakery_name = StringField('Nom Boulangerie', validators=[DataRequired()])
    submit = SubmitField('Connexion')

class RegisterForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=4)])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    bakery_name = StringField('Nom Boulangerie', validators=[DataRequired()])
    super_pass = PasswordField('Super Mot de Passe', validators=[DataRequired()])
    submit = SubmitField('Inscription')

class AgentForm(FlaskForm):
    full_name = StringField('Nom Complet', validators=[DataRequired()])
    address = StringField('Adresse')
    phone = StringField('Téléphone', validators=[Length(min=10)])
    submit = SubmitField('Ajouter/Modifier')

class ExpenseForm(FlaskForm):
    name = StringField('Nom Dépense', validators=[DataRequired()])
    amount = FloatField('Montant (FCFA)', validators=[DataRequired(), NumberRange(min=0)])
    date = DateField('Date', default=datetime.utcnow)
    submit = SubmitField('Ajouter')

class SalaryAdvanceForm(FlaskForm):
    agent_id = SelectField('Agent', coerce=int, validators=[DataRequired()])
    amount = FloatField('Montant (FCFA)', validators=[DataRequired(), NumberRange(min=0)])
    date = DateField('Date', default=datetime.utcnow)
    submit = SubmitField('Ajouter Avance')

class FollowupForm(FlaskForm):
    agent_id = SelectField('Agent', coerce=int, validators=[DataRequired()])
    date = DateField('Date', default=datetime.utcnow, validators=[DataRequired()])
    pain500_matin = IntegerField('Pain 500g Matin', default=0, validators=[Optional(), NumberRange(min=0)])
    pain500_soir = IntegerField('Pain 500g Soir', default=0, validators=[Optional(), NumberRange(min=0)])
    pain1k_matin = IntegerField('Pain 1kg Matin', default=0, validators=[Optional(), NumberRange(min=0)])
    pain1k_soir = IntegerField('Pain 1kg Soir', default=0, validators=[Optional(), NumberRange(min=0)])
    retour500 = IntegerField('Retour Pain 500g', default=0, validators=[Optional(), NumberRange(min=0)])
    retour1k = IntegerField('Retour Pain 1kg', default=0, validators=[Optional(), NumberRange(min=0)])
    ration_source = SelectField('Source Ration', choices=[('500', '500g'), ('1k', '1kg')], default='500')
    ration_amount = IntegerField('Ration Amount', default=0, validators=[Optional(), NumberRange(min=0)])
    prix_unit500 = FloatField('Prix Unitaire 500g (FCFA)', default=0, validators=[Optional(), NumberRange(min=0)])
    prix_unit1k = FloatField('Prix Unitaire 1kg (FCFA)', default=0, validators=[Optional(), NumberRange(min=0)])
    avance = FloatField('Avance (FCFA)', default=0, validators=[Optional(), NumberRange(min=0)])
    submit = SubmitField('Enregistrer')