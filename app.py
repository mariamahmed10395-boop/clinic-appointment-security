from flask import Flask
from db import init_db
from routes.admin_routes import admin_bp

app = Flask(__name__)
app.secret_key = "dev-secret-key-change-later"

init_db()
app.register_blueprint(admin_bp)

# بعد ما مسؤول تاسك 1 و 2 يجهزوا ملفاتهم، يتفعلوا هنا:
# from routes.auth_routes import auth_bp
# from routes.patient_routes import patient_bp
# app.register_blueprint(auth_bp)
# app.register_blueprint(patient_bp)

if __name__ == "__main__":
    app.run(debug=True)