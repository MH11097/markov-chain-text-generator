"""
Markov Chain Text Generator - Vietnamese Demo
A Flask application demonstrating Markov Chain text generation for Vietnamese.
"""

from flask import Flask


def create_app() -> Flask:
    """Application factory pattern."""
    app = Flask(__name__,
                template_folder='../templates',
                static_folder='../static')

    from .routes import main_bp
    from .routes_education import education_bp
    from .routes_interactive import interactive_bp
    from .routes_custom import custom_bp

    app.register_blueprint(main_bp)
    app.register_blueprint(education_bp)
    app.register_blueprint(interactive_bp)
    app.register_blueprint(custom_bp)

    return app
