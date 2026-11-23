"""
Flask Application Entry Point for Nexora Authentication & User Service.
"""

import sys
from pathlib import Path

# Ensure service root directory is in sys.path so 'app' is always resolvable
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import os
from flask import Flask, jsonify
from flask_cors import CORS
from app.config.settings import settings
from app.config.db import init_indexes
from app.routes.auth_routes import auth_bp
from app.routes.user_routes import user_bp


def create_app() -> Flask:
    app = Flask(__name__)

    # CORS configuration
    CORS(
        app,
        resources={r"/api/*": {"origins": "*"}},
        supports_credentials=True,
    )

    # Register API Blueprints
    app.register_blueprint(auth_bp, url_prefix="/api/auth")
    app.register_blueprint(user_bp, url_prefix="/api/users")

    # Global Error Handlers
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({"success": False, "message": "API endpoint not found."}), 404

    @app.errorhandler(405)
    def method_not_allowed(e):
        return jsonify({"success": False, "message": "Method not allowed for this endpoint."}), 405

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({"success": False, "message": "Internal server error occurred."}), 500

    @app.route("/", methods=["GET"])
    def root():
        return jsonify({
            "service": "Nexora Auth & User Service",
            "version": "1.0.0",
            "status": "online",
            "endpoints": [
                "/api/auth/register",
                "/api/auth/register-seller",
                "/api/auth/login",
                "/api/auth/refresh",
                "/api/auth/logout",
                "/api/users/profile",
                "/api/users/sellers",
                "/api/users/customers",
                "/api/users/stats"
            ]
        }), 200

    # Ensure collection indexes on startup
    try:
        init_indexes()
    except Exception as e:
        app.logger.warning(f"Startup index verification skipped: {e}")

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.getenv("AUTH_SERVICE_PORT", 5001))
    print(f"🚀 Nexora Auth & User Service running on http://localhost:{port}")
    app.run(host="0.0.0.0", port=port, debug=True)
