"""Unit tests for portfolio core logic."""
import pytest

import portfolio


@pytest.fixture
def empty_store(tmp_path, monkeypatch):
    monkeypatch.setattr(portfolio, "DATA_FILE",
                        str(tmp_path / "portfolio.json"))
    monkeypatch.setattr(portfolio, "MESSAGES_FILE",
                        str(tmp_path / "messages.json"))
    return tmp_path


def _seed(empty_store):
    monkeypatch_data = {
        "profile": {"name": "Test Person", "title": "Developer",
                    "location": "Test City", "email": "test@example.com",
                    "phone": "03000000000", "about": "About me.",
                    "tagline": "", "github": "", "linkedin": ""},
        "skills": [], "projects": [], "experience": [], "education": [],
    }
    portfolio.save_portfolio(monkeypatch_data)


def test_add_skill_and_duplicate_rejected(empty_store):
    _seed(empty_store)
    skill = portfolio.add_skill("Flask", "Frameworks", "Advanced")
    assert skill["name"] == "Flask"
    assert portfolio.stats()["skills"] == 1
    with pytest.raises(portfolio.PortfolioError):
        portfolio.add_skill("flask", "Frameworks")


def test_add_skill_bad_level_raises(empty_store):
    _seed(empty_store)
    with pytest.raises(portfolio.PortfolioError):
        portfolio.add_skill("Go", "Languages", "Wizard")


def test_add_project_and_resume_text(empty_store):
    _seed(empty_store)
    project = portfolio.add_project("Demo App", "A demo project.",
                                    "Flask", "https://example.com", 2026)
    assert project["year"] == 2026
    text = portfolio.resume_text()
    assert "Demo App" in text
    assert "Test Person" in text


def test_add_project_bad_link_raises(empty_store):
    _seed(empty_store)
    with pytest.raises(portfolio.PortfolioError):
        portfolio.add_project("Bad", "Desc.", link="not-a-url")


def test_add_experience(empty_store):
    _seed(empty_store)
    entry = portfolio.add_experience("Intern", "Acme", "Jun 2026",
                                     "Did things.")
    assert entry["company"] == "Acme"
    assert portfolio.stats()["experience"] == 1


def test_contact_message_round_trip(empty_store):
    _seed(empty_store)
    entry = portfolio.add_message("Visitor", "visitor@example.com",
                                  "Hello, nice portfolio!")
    assert entry["id"] == 1
    assert len(portfolio.load_messages()) == 1
    portfolio.delete_message(entry["id"])
    assert portfolio.load_messages() == []
    with pytest.raises(portfolio.PortfolioError):
        portfolio.add_message("Visitor", "not-an-email", "Hi.")
