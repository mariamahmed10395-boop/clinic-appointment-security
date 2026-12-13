from werkzeug.security import generate_password_hash
from db import get_connection, init_db

USERS = [
    ("Admin", "admin@clinic.com", "Admin@1234", "admin"),
    ("Dr. Sarah - Internal Medicine", "sarah@clinic.com", "Doctor@1234", "doctor"),
    ("Dr. Karim - Orthopedics", "karim@clinic.com", "Doctor@1234", "doctor"),
]

init_db()
conn = get_connection()
for name, email, password, role in USERS:
    conn.execute(
        "INSERT OR IGNORE INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
        (name, email, generate_password_hash(password), role),
    )
conn.commit()
conn.close()
print("Done: admin and doctors added.")