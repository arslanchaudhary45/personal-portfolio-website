#!/usr/bin/env python3
"""Personal Portfolio Website — web UI (Flask).

Reuses the logic in portfolio.py; this file only adds HTTP routes and
pages. Run it with:

    pip install -r requirements.txt
    python app.py

Then open http://127.0.0.1:5000 in your browser.
Set the PORT environment variable to use a different port.
The command-line app still works exactly as before:
python3 portfolio.py --help
"""

import os
import sys

from flask import Flask, flash, redirect, render_template, request, url_for

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import portfolio

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-only-key")

APP_NAME = "Personal Portfolio Website"
APP_TAGLINE = "Skills, projects, experience, resume and contact"


@app.context_processor
def inject_globals():
    return {"app_name": APP_NAME, "app_tagline": APP_TAGLINE}


@app.route("/")
def index():
    data = portfolio.load_portfolio()
    return render_template("index.html", profile=data["profile"],
                           skills=data["skills"],
                           projects=data["projects"],
                           experience=data["experience"],
                           education=data["education"],
                           messages=portfolio.load_messages(),
                           stats=portfolio.stats(),
                           levels=portfolio.SKILL_LEVELS)


@app.route("/resume")
def resume():
    data = portfolio.load_portfolio()
    return render_template("resume.html", profile=data["profile"],
                           skills=data["skills"],
                           projects=data["projects"],
                           experience=data["experience"],
                           education=data["education"],
                           resume_text=portfolio.resume_text())


@app.route("/contact", methods=["POST"])
def contact():
    try:
        entry = portfolio.add_message(request.form.get("name", ""),
                                      request.form.get("email", ""),
                                      request.form.get("message", ""))
    except portfolio.PortfolioError as exc:
        flash(str(exc), "error")
        return redirect(url_for("index"))
    flash(f"Thanks {entry['name']} — your message was received.", "success")
    return redirect(url_for("index"))


@app.route("/add-skill", methods=["POST"])
def add_skill():
    try:
        portfolio.add_skill(request.form.get("name", ""),
                            request.form.get("category", ""),
                            request.form.get("level", "Intermediate"))
    except portfolio.PortfolioError as exc:
        flash(str(exc), "error")
    else:
        flash("Skill added.", "success")
    return redirect(url_for("index"))


@app.route("/add-project", methods=["POST"])
def add_project():
    try:
        year = request.form.get("year", "").strip()
        portfolio.add_project(request.form.get("title", ""),
                              request.form.get("description", ""),
                              request.form.get("tech", ""),
                              request.form.get("link", ""),
                              int(year) if year else None)
    except (portfolio.PortfolioError, ValueError) as exc:
        flash(str(exc), "error")
    else:
        flash("Project added.", "success")
    return redirect(url_for("index"))


@app.route("/add-experience", methods=["POST"])
def add_experience():
    try:
        portfolio.add_experience(request.form.get("role", ""),
                                 request.form.get("company", ""),
                                 request.form.get("period", ""),
                                 request.form.get("description", ""))
    except portfolio.PortfolioError as exc:
        flash(str(exc), "error")
    else:
        flash("Experience added.", "success")
    return redirect(url_for("index"))


@app.route("/message/delete/<int:message_id>", methods=["POST"])
def delete_message(message_id):
    try:
        portfolio.delete_message(message_id)
    except portfolio.PortfolioError as exc:
        flash(str(exc), "error")
    else:
        flash("Message deleted.", "success")
    return redirect(url_for("index"))


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="127.0.0.1", port=port)
