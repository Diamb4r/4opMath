from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager
from flask_migrate import Migrate
from app.utils.config import Config
from app.utils.logger import setup_logger
import os
from app.models import Course, Lesson, QuizAttempt, User
from app.views import auth_bp, dash_bp, pedago_bp
from flask_login import login_required, current_user
from app.extensions import csrf, db, login_manager, migrate

logger = setup_logger()

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # Initialize extensions
    db.init_app(app)
    login_manager.init_app(app)
    migrate.init_app(app, db)
    csrf.init_app(app)

    # Set up logging
    app.logger.handlers = logger.handlers
    app.logger.setLevel(logger.level)

    # Ensure upload folder exists
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(dash_bp)
    app.register_blueprint(pedago_bp)

    with app.app_context():
        db.create_all()

    @login_manager.user_loader
    def load_user(user_id):
        return User.query.get(int(user_id))

    @app.route('/dashboard')
    @login_required
    def dashboard():
        stats = {
            'courses': Course.query.count(),
            'lessons': Lesson.query.count(),
            'quiz_attempts': QuizAttempt.query.filter_by(user_id=current_user.id).count(),
        }
        recent_attempts = (
            QuizAttempt.query
            .filter_by(user_id=current_user.id)
            .order_by(QuizAttempt.created_at.desc())
            .limit(5)
            .all()
        )
        last_attempt = recent_attempts[0] if recent_attempts else None
        return render_template(
            'dashboard.html',
            stats=stats,
            recent_attempts=recent_attempts,
            last_attempt=last_attempt,
        )

    @app.route('/')
    def home():
        return render_template('home.html')

    @app.errorhandler(403)
    def forbidden(_error):
        return render_template('403.html'), 403

    @app.errorhandler(404)
    def not_found(_error):
        return render_template('404.html'), 404

    return app



