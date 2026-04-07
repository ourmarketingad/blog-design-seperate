from flask import Flask, render_template
import config

app = Flask(__name__)
app.secret_key = config.SECRET_KEY

from api.routes import api_bp
app.register_blueprint(api_bp)


@app.route("/")
def index():
    return render_template("html_converter.html")


@app.route("/login")
def login():
    return render_template("login.html")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=config.PORT, debug=config.DEBUG)
