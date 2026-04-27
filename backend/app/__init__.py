# backend/app/__init__.py

from flask import Flask, send_from_directory
from app.extensions import mongo, jwt, cors, init_jwt_handlers
from app.config.config import DevelopmentConfig, ProductionConfig
from app.utils.error_handler import register_error_handlers

import os
import logging


def create_app():
    app = Flask(__name__, instance_relative_config=True)

    # Load environment config
    env = os.getenv("FLASK_ENV", "development")

    if env == "production":
        app.config.from_object(ProductionConfig)
    else:
        app.config.from_object(DevelopmentConfig)

    app.config["JSON_SORT_KEYS"] = False

    # Setup upload folder inside instance
    upload_path = os.path.join(app.instance_path, "uploads")
    os.makedirs(upload_path, exist_ok=True)
    app.config["UPLOAD_FOLDER"] = upload_path

    # Logging setup
    logging.basicConfig(level=logging.INFO)

    @app.before_request
    def log_request():
        app.logger.info("Incoming request")

    # Initialize extensions
    cors.init_app(
        app,
        resources={r"/api/*": {"origins": os.getenv("CORS_ORIGIN", "*")}},
        supports_credentials=True
    )

    mongo.init_app(app)
    jwt.init_app(app)
    init_jwt_handlers(app)

    # Register global error handlers
    register_error_handlers(app)

    # Import routes (avoid circular imports)
    from app.routes.auth_routes import bp as auth_bp
    from app.routes.jobs import bp as jobs_bp
    from app.routes.interviews import bp as interviews_bp
    from app.routes.analysis_routes import bp as analysis_bp
    from app.routes.questions import bp as questions_bp
    from app.routes.practice import bp as practice_bp
    from app.routes.applications import bp as applications_bp
    from app.routes.users import bp as users_bp
    from app.routes.recruiter import bp as recruiter_bp

    # Register blueprints
    app.register_blueprint(auth_bp, url_prefix="/api/v1/auth")
    app.register_blueprint(jobs_bp, url_prefix="/api/v1/jobs")
    app.register_blueprint(interviews_bp, url_prefix="/api/v1/interviews")
    app.register_blueprint(analysis_bp, url_prefix="/api/v1/analysis")
    app.register_blueprint(questions_bp, url_prefix="/api/v1/questions")
    app.register_blueprint(applications_bp, url_prefix="/api/v1/applications")
    app.register_blueprint(practice_bp, url_prefix="/api/v1/practice")
    app.register_blueprint(users_bp, url_prefix="/api/v1/users")
    app.register_blueprint(recruiter_bp, url_prefix="/api/v1/recruiter")

    # Serve uploaded files
    @app.route("/uploads/<path:filename>")
    def serve_uploads(filename):
        return send_from_directory(app.config["UPLOAD_FOLDER"], filename)

    # Root endpoint
    @app.route("/")
    def root():
        return {"message": "TalentScope AI API is running"}

    # Health check
    @app.route("/api/v1/health", methods=["GET"])
    def health_check():
        return {"status": "Backend Running Successfully"}, 200

    return app