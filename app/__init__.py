# app/__init__.py
from flask import Flask
from config import Config
from .extensions import db, login_manager # <-- MUDANÇA IMPORTANTE AQUI

def create_app(config_class=Config):
    app = Flask(__name__)
    app.config.from_object(config_class)

    # Inicializa as extensões com a aplicação
    db.init_app(app)
    login_manager.init_app(app)
    login_manager.login_view = 'main.login' # Define a página de login

    # Importa e registra os Blueprints
    from .routes import bp as main_blueprint
    app.register_blueprint(main_blueprint)
    
    from .silvino_routes import silvino_bp
    app.register_blueprint(silvino_bp)

    @login_manager.user_loader
    def load_user(user_id):
        from .models import Usuario
        return Usuario.query.get(int(user_id))
    
    with app.app_context():
        db.create_all()

    return app