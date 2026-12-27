import secrets
from flask import Flask, abort, request, session, redirect, url_for, flash, jsonify
from config import Config
from database import db
from routes import auth, transcripts

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    db.init(app)
    app.register_blueprint(auth.bp)
    app.register_blueprint(transcripts.bp)

    def csrf_token():
        return session.setdefault("csrf", secrets.token_hex(16))
    app.jinja_env.globals["csrf_token"] = csrf_token

    @app.before_request
    def check_csrf():
        if request.method == "POST":
            sent = request.form.get("csrf") or request.headers.get("X-CSRF")
            if not sent or sent != session.get("csrf"):
                abort(400)

    @app.errorhandler(413)
    def too_big(e):
        return jsonify(error="File is larger than 25 MB."), 413

    return app

if __name__ == "__main__":
    create_app().run(debug=False, port=5000)
