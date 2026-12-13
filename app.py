import os
from flask import Flask
from db import init_db
from routes.admin_routes import admin_bp
from routes.auth_routes import auth_bp
from routes.patient_routes import patient_bp

app = Flask(__name__, template_folder="templates")
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key-change-later")

app.config["SESSION_COOKIE_HTTPONLY"] = True
app.config["SESSION_COOKIE_SAMESITE"] = "Lax"

init_db()
app.register_blueprint(admin_bp)
app.register_blueprint(auth_bp)
app.register_blueprint(patient_bp)

@app.after_request
def add_security_headers(response):
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "style-src 'self' 'unsafe-inline'; "
        "script-src 'self'; "
        "frame-ancestors 'self';"
    )
    response.headers["X-Frame-Options"] = "SAMEORIGIN"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["Server"] = "SecureApp"
    return response

if __name__ == "__main__":
    app.run(debug=False)