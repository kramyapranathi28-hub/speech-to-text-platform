import os, tempfile
from flask import (Blueprint, render_template, request, redirect, url_for, session,
                   flash, abort, jsonify, Response, current_app)
from werkzeug.utils import secure_filename
from database import db
from services.transcriber import transcribe
from routes.auth import login_required

bp = Blueprint("main", __name__)

def owned(tid):
    return db.get(session["uid"], tid) or abort(404)

@bp.route("/")
@login_required
def dashboard():
    uid = session["uid"]
    return render_template("dashboard.html", total=len(db.search(uid)),
        processed=db.get_user("id", uid)["processed"], items=db.search(uid, limit=5))

@bp.route("/history")
@login_required
def history():
    q = request.args.get("q", "").strip()
    return render_template("history.html", q=q, items=db.search(session["uid"], q))

@bp.route("/upload", methods=["GET", "POST"])
@login_required
def upload():
    if request.method == "GET":
        return render_template("upload.html")
    f = request.files.get("audio")
    if not f or not f.filename:
        return jsonify(error="Choose an audio file first."), 400
    ext = os.path.splitext(f.filename)[1].lower()
    if ext not in current_app.config["ALLOWED"]:
        return jsonify(error="Only MP3, WAV, M4A and WEBM files are supported."), 400
    name = secure_filename(f.filename) or "audio" + ext
    fd, path = tempfile.mkstemp(suffix=ext)
    os.close(fd)
    try:
        f.save(path)
        text, duration = transcribe(path, current_app.config["WHISPER_MODEL"])
    except Exception:
        current_app.logger.exception("Transcription failed")
        return jsonify(error="Could not transcribe this file. Check that it is valid audio and FFmpeg is installed."), 500
    finally:
        os.remove(path)
    title = request.form.get("title", "").strip()[:100] or os.path.splitext(name)[0]
    tid = db.add(session["uid"], title, name, text or "(No speech detected)", duration)
    return jsonify(id=tid, text=text or "(No speech detected)")

@bp.route("/transcript/<tid>")
@login_required
def view(tid):
    return render_template("view.html", t=owned(tid))

@bp.route("/transcript/<tid>/download")
@login_required
def download(tid):
    t = owned(tid)
    name = secure_filename(t["title"]) or "transcript"
    return Response(t["text"], mimetype="text/plain",
        headers={"Content-Disposition": f'attachment; filename="{name}.txt"'})

@bp.post("/transcript/<tid>/delete")
@login_required
def delete(tid):
    owned(tid)
    db.delete(session["uid"], tid)
    flash("Transcription deleted.")
    return redirect(url_for("main.history"))
