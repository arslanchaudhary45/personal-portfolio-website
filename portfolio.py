#!/usr/bin/env python3
"""Personal Portfolio Website — showcase skills, projects, experience,
resume and contact information.

Architecture
------------
This module is the **service layer**: it owns the portfolio data
(``portfolio.json``) and the contact messages (``messages.json``) and
exposes typed functions for reading and updating them. The Flask web
app (``app.py``) and the command-line app below both reuse these
functions; neither duplicates the data logic. Standard library only.

Edit ``portfolio.json`` to make this portfolio yours — the site
renders whatever is in that file.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
from datetime import date

DATA_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         "portfolio.json")
MESSAGES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                             "messages.json")

SKILL_LEVELS = ("Beginner", "Intermediate", "Advanced", "Expert")


class PortfolioError(ValueError):
    """Raised when a portfolio operation is invalid (bad input, missing)."""


# ---------------------------------------------------------------------------
# Persistence
# ---------------------------------------------------------------------------

def _load_json(path: str, default):
    """Load JSON from ``path``; return ``default`` when missing/corrupt."""
    if not os.path.exists(path):
        return default
    with open(path, "r", encoding="utf-8") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            print(f"Warning: {path} is corrupted; using defaults.",
                  file=sys.stderr)
            return default
    return data if type(data) is type(default) else default


def _save_json(path: str, data) -> None:
    """Persist ``data`` to ``path`` as indented JSON."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def load_portfolio() -> dict:
    """Load the portfolio content (profile, skills, projects, ...)."""
    data = _load_json(DATA_FILE, {})
    for key in ("profile", "skills", "projects", "experience", "education"):
        data.setdefault(key, [] if key != "profile" else {})
    return data


def save_portfolio(data: dict) -> None:
    """Persist the portfolio content."""
    _save_json(DATA_FILE, data)


def load_messages() -> list[dict]:
    """Load contact messages (empty list when none exist yet)."""
    return _load_json(MESSAGES_FILE, [])


def save_messages(messages: list[dict]) -> None:
    """Persist contact messages."""
    _save_json(MESSAGES_FILE, messages)


# ---------------------------------------------------------------------------
# Service operations
# ---------------------------------------------------------------------------

def _next_id(items: list[dict]) -> int:
    """Return the next free id for a list of dicts with ``id`` keys."""
    return max((item.get("id", 0) for item in items), default=0) + 1


def _require(value: str, label: str) -> str:
    """Strip ``value`` and raise :class:`PortfolioError` when blank."""
    value = (value or "").strip()
    if not value:
        raise PortfolioError(f"{label} is required.")
    return value


def add_skill(name: str, category: str, level: str = "Intermediate") -> dict:
    """Add a skill and return it.

    Raises :class:`PortfolioError` on a blank name/category, an unknown
    level, or a skill that already exists (case-insensitive).
    """
    name = _require(name, "Skill name")
    category = _require(category, "Skill category")
    if level not in SKILL_LEVELS:
        raise PortfolioError(f"Invalid level {level!r}: expected one of "
                             f"{', '.join(SKILL_LEVELS)}.")
    data = load_portfolio()
    if any(s["name"].lower() == name.lower() for s in data["skills"]):
        raise PortfolioError(f"Skill {name!r} is already listed.")
    skill = {"name": name, "category": category, "level": level}
    data["skills"].append(skill)
    save_portfolio(data)
    return skill


def remove_skill(name: str) -> dict:
    """Remove a skill by name (case-insensitive) and return it."""
    data = load_portfolio()
    for skill in data["skills"]:
        if skill["name"].lower() == name.strip().lower():
            data["skills"].remove(skill)
            save_portfolio(data)
            return skill
    raise PortfolioError(f"No skill named {name!r}.")


def add_project(title: str, description: str, tech: str = "",
                link: str = "", year: int | None = None) -> dict:
    """Add a project and return it.

    Raises :class:`PortfolioError` on a blank title/description, a bad
    link (must start with http:// or https://) or a bad year.
    """
    title = _require(title, "Project title")
    description = _require(description, "Project description")
    link = (link or "").strip()
    if link and not link.startswith(("http://", "https://")):
        raise PortfolioError("Project link must start with http:// or "
                             f"https://, got {link!r}.")
    if year is None:
        year = date.today().year
    if not 1990 <= year <= date.today().year + 1:
        raise PortfolioError(f"Invalid year {year}.")
    data = load_portfolio()
    project = {"title": title, "description": description,
               "tech": (tech or "").strip(), "link": link, "year": year}
    data["projects"].append(project)
    save_portfolio(data)
    return project


def add_experience(role: str, company: str, period: str,
                   description: str = "") -> dict:
    """Add a work-experience entry and return it."""
    role = _require(role, "Role")
    company = _require(company, "Company")
    period = _require(period, "Period")
    data = load_portfolio()
    entry = {"role": role, "company": company, "period": period,
             "description": (description or "").strip()}
    data["experience"].append(entry)
    save_portfolio(data)
    return entry


def add_message(name: str, email: str, message: str) -> dict:
    """Save a contact-form message and return it.

    Raises :class:`PortfolioError` on a blank name/message or a bad
    email address.
    """
    name = _require(name, "Your name")
    message = _require(message, "Message")
    email = (email or "").strip()
    if "@" not in email or "." not in email.split("@")[-1]:
        raise PortfolioError("A valid email address is required.")
    messages = load_messages()
    entry = {"id": _next_id(messages), "name": name, "email": email,
             "message": message, "created": date.today().isoformat()}
    messages.append(entry)
    save_messages(messages)
    return entry


def delete_message(message_id: int) -> dict:
    """Delete a contact message and return it."""
    messages = load_messages()
    for entry in messages:
        if entry["id"] == message_id:
            messages.remove(entry)
            save_messages(messages)
            return entry
    raise PortfolioError(f"No message with id {message_id}.")


def stats() -> dict:
    """Return counts of skills, projects, experience and messages."""
    data = load_portfolio()
    return {"skills": len(data["skills"]),
            "projects": len(data["projects"]),
            "experience": len(data["experience"]),
            "education": len(data["education"]),
            "messages": len(load_messages())}


def resume_text() -> str:
    """Render the portfolio as plain text (the printable resume)."""
    data = load_portfolio()
    profile = data["profile"]
    lines = [profile.get("name", "Portfolio"),
             profile.get("title", ""),
             f"{profile.get('location', '')} | {profile.get('email', '')} | "
             f"{profile.get('phone', '')}",
             "",
             "ABOUT",
             profile.get("about", ""),
             "",
             "SKILLS"]
    for skill in data["skills"]:
        lines.append(f"  - {skill['name']} ({skill['category']}, "
                     f"{skill['level']})")
    lines += ["", "EXPERIENCE"]
    for entry in data["experience"]:
        lines.append(f"  {entry['role']} — {entry['company']} "
                     f"({entry['period']})")
        if entry.get("description"):
            lines.append(f"    {entry['description']}")
    lines += ["", "PROJECTS"]
    for project in data["projects"]:
        lines.append(f"  {project['title']} ({project['year']}) — "
                     f"{project.get('tech', '')}")
        lines.append(f"    {project['description']}")
        if project.get("link"):
            lines.append(f"    {project['link']}")
    lines += ["", "EDUCATION"]
    for edu in data["education"]:
        lines.append(f"  {edu['degree']} — {edu['school']} "
                     f"({edu['period']})")
    return "\n".join(lines) + "\n"


# ---------------------------------------------------------------------------
# Command-line wrappers
# ---------------------------------------------------------------------------

def cmd_show(args: argparse.Namespace) -> int:
    """Print the portfolio profile and section counts."""
    data = load_portfolio()
    profile = data["profile"]
    print(f"{profile.get('name', '')} — {profile.get('title', '')}")
    print(f"{profile.get('location', '')} | {profile.get('email', '')}")
    print()
    print(profile.get("about", ""))
    print()
    for key, value in stats().items():
        print(f"{key}: {value}")
    return 0


def cmd_list(args: argparse.Namespace) -> int:
    """List one section (skills, projects, experience or education)."""
    data = load_portfolio()
    section = data[args.section]
    if not section:
        print(f"No {args.section} listed.")
        return 0
    for item in section:
        if args.section == "skills":
            print(f"  - {item['name']} ({item['category']}, "
                  f"{item['level']})")
        elif args.section == "projects":
            print(f"  - {item['title']} ({item['year']}): "
                  f"{item['description']}")
        elif args.section == "experience":
            print(f"  - {item['role']} — {item['company']} "
                  f"({item['period']})")
        else:
            print(f"  - {item['degree']} — {item['school']} "
                  f"({item['period']})")
    return 0


def cmd_add_skill(args: argparse.Namespace) -> int:
    """Add a skill from parsed CLI arguments."""
    try:
        skill = add_skill(args.name, args.category, args.level)
    except PortfolioError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(f"Added skill: {skill['name']} ({skill['category']}, "
          f"{skill['level']}).")
    return 0


def cmd_add_project(args: argparse.Namespace) -> int:
    """Add a project from parsed CLI arguments."""
    try:
        project = add_project(args.title, args.description, args.tech or "",
                              args.link or "", args.year)
    except PortfolioError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(f"Added project: {project['title']} ({project['year']}).")
    return 0


def cmd_add_experience(args: argparse.Namespace) -> int:
    """Add an experience entry from parsed CLI arguments."""
    try:
        entry = add_experience(args.role, args.company, args.period,
                               args.description or "")
    except PortfolioError as exc:
        print(f"Error: {exc}", file=sys.stderr)
        return 1
    print(f"Added experience: {entry['role']} at {entry['company']}.")
    return 0


def cmd_messages(args: argparse.Namespace) -> int:
    """List contact messages from parsed CLI arguments."""
    messages = load_messages()
    if not messages:
        print("No messages yet.")
        return 0
    for entry in messages:
        print(f"[{entry['id']}] {entry['name']} <{entry['email']}> "
              f"({entry['created']}): {entry['message']}")
    return 0


def cmd_resume(args: argparse.Namespace) -> int:
    """Print the plain-text resume."""
    print(resume_text(), end="")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Build the command-line argument parser."""
    parser = argparse.ArgumentParser(
        prog="portfolio.py",
        description="Personal Portfolio Website — skills, projects, "
                    "experience, resume and contact information.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_show = sub.add_parser("show", help="Show the profile and counts.")
    p_show.set_defaults(func=cmd_show)

    p_list = sub.add_parser("list", help="List a section.")
    p_list.add_argument("section", choices=("skills", "projects",
                                            "experience", "education"))
    p_list.set_defaults(func=cmd_list)

    p_skill = sub.add_parser("add-skill", help="Add a skill.")
    p_skill.add_argument("--name", required=True, help="Skill name.")
    p_skill.add_argument("--category", required=True,
                         help="Skill category, e.g. Languages.")
    p_skill.add_argument("--level", choices=SKILL_LEVELS,
                         default="Intermediate", help="Skill level.")
    p_skill.set_defaults(func=cmd_add_skill)

    p_project = sub.add_parser("add-project", help="Add a project.")
    p_project.add_argument("--title", required=True, help="Project title.")
    p_project.add_argument("--description", required=True,
                           help="Project description.")
    p_project.add_argument("--tech", default="",
                           help="Technologies, e.g. 'Flask, PostgreSQL'.")
    p_project.add_argument("--link", default="", help="Project URL.")
    p_project.add_argument("--year", type=int, default=None,
                           help="Year (default: this year).")
    p_project.set_defaults(func=cmd_add_project)

    p_exp = sub.add_parser("add-experience", help="Add work experience.")
    p_exp.add_argument("--role", required=True, help="Job title.")
    p_exp.add_argument("--company", required=True, help="Company.")
    p_exp.add_argument("--period", required=True,
                       help="Period, e.g. 'Jul 2026 – Aug 2026'.")
    p_exp.add_argument("--description", default="",
                       help="What you did there.")
    p_exp.set_defaults(func=cmd_add_experience)

    p_msg = sub.add_parser("messages", help="List contact messages.")
    p_msg.set_defaults(func=cmd_messages)

    p_res = sub.add_parser("resume", help="Print the plain-text resume.")
    p_res.set_defaults(func=cmd_resume)

    return parser


def main(argv: list[str] | None = None) -> int:
    """Entry point for the command-line app."""
    parser = build_parser()
    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
