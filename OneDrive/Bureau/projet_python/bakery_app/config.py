import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-key-change-in-prod'
    SQLALCHEMY_DATABASE_URI = 'mysql+mysqlconnector://root:@localhost/bakery_db'  # Adaptez user/pass
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SUPER_PASSWORD = '135002'