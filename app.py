from flask import Flask, render_template

from database.db import init_db

from routes.auth import auth_bp
from routes.citizen import citizen_bp

app = Flask(__name__)

app.config["SECRET_KEY"] = "cleantrack-development-secret"

# Register blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(citizen_bp)


@app.route("/")
def home():
    return render_template("index.html")


with app.app_context():
    init_db()


if __name__ == "__main__":
    app.run(debug=True)