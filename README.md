# Personal Portfolio Website

Showcase your skills, projects, experience, resume, and contact
information. All content lives in `portfolio.json` — edit that one
file to make the portfolio yours. Contact-form messages are saved in
`messages.json`. Use it from the command line or from the web app below.

## Web app

```bash
cd personal-portfolio-website
pip install -r requirements.txt
python app.py
```

Then open http://127.0.0.1:5000 in your browser. The web app shows the
full portfolio (about, skills, projects, experience, education), a
printable resume page at `/resume`, forms to add skills, projects and
experience, and a working contact form. Set the `PORT` environment
variable to run on a different port.

## Requirements

- Python 3.12+
- Flask (for the web app only; see `requirements.txt`)

## Command line

```bash
cd personal-portfolio-website
python3 portfolio.py --help
```

## Commands

### Show the profile

```bash
python3 portfolio.py show
python3 portfolio.py list skills
python3 portfolio.py list projects
python3 portfolio.py list experience
python3 portfolio.py list education
```

### Add a skill

```bash
python3 portfolio.py add-skill --name "Django" --category Frameworks --level Intermediate
```

Levels: Beginner, Intermediate, Advanced, Expert.

### Add a project

```bash
python3 portfolio.py add-project --title "My App" --description "What it does." --tech "Flask, PostgreSQL" --link https://example.com --year 2026
```

### Add experience

```bash
python3 portfolio.py add-experience --role "Intern" --company "Acme" --period "Jun 2026 – Aug 2026" --description "What you did there."
```

### Contact messages and resume

```bash
python3 portfolio.py messages
python3 portfolio.py resume
```

## Data

Portfolio content is saved in `portfolio.json` in this folder (profile,
skills, projects, experience, education). The file ships with demo
content so the site is not empty on first run — replace it with your
own details. Contact messages are saved in `messages.json`.
