# app/extensions.py
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager

# Criamos as instâncias aqui, sem nenhuma aplicação associada ainda.
db = SQLAlchemy()
login_manager = LoginManager()