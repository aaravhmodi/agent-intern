import re

import pytest

from internship_agent import search
from internship_agent.config import get_settings
from internship_agent.sources import form_d
from internship_agent.sources.startup_jobs import is_intern_engineering


def test_your_search_changes_the_wording_and_the_default_does_not(tmp_path, monkeypatch) -> None:
    config = get_settings().model_copy(update={"data_dir": tmp_path})
    monkeypatch.setattr(search, "get_settings", lambda: config)
    ask = "A Winter 2027 (Jan-Apr) software engineering internship. I did SWE work."
    assert search.tailor(ask) == ask
    assert search.default_term()

    search.save(
        search.Search(
            term="Summer 2027", months="May-August", role="data science", details="health"
        )
    )
    assert search.tailor(ask) == (
        "A Summer 2027 (May-August) data science internship. I did SWE work."
    )
    assert "health" in search.with_details("Score this.")
    assert not search.default_term()


def test_the_fields_you_pick_decide_which_jobs_count(tmp_path, monkeypatch) -> None:
    config = get_settings().model_copy(update={"data_dir": tmp_path})
    monkeypatch.setattr(search, "get_settings", lambda: config)
    titles = [
        "Software Engineering Intern",
        "FPGA Design Intern",
        "Electrical Engineering Co-op",
        "Hardware Sales Intern",
    ]

    def kept() -> list[str]:
        return [t for t in titles if is_intern_engineering(t)]

    assert kept() == ["Software Engineering Intern", "Electrical Engineering Co-op"]
    search.save(search.Search(fields=["hardware"], role="hardware engineering"))
    assert kept() == ["FPGA Design Intern"]
    search.save(search.Search(fields=["electrical"], role="electrical engineering"))
    assert kept() == ["Electrical Engineering Co-op"]
    assert search.tailor("a software engineering intern at software and AI companies") == (
        "an electrical engineering intern at electrical companies"
    )


def test_every_field_has_a_working_title_filter(tmp_path, monkeypatch) -> None:
    config = get_settings().model_copy(update={"data_dir": tmp_path})
    monkeypatch.setattr(search, "get_settings", lambda: config)
    samples = {
        "mechanical": "Mechanical Engineering Intern",
        "civil": "Civil Engineering Co-op",
        "chemical": "Process Engineering Intern",
        "biomedical": "Biomedical Engineering Intern",
        "aerospace": "Propulsion Intern",
    }
    for field, title in samples.items():
        search.save(search.Search(fields=[field]))
        assert is_intern_engineering(title), field
        assert not is_intern_engineering("Marketing Intern"), field
    for _, pattern in search.FIELDS.values():
        re.compile(pattern)
    with pytest.raises(ValueError):
        search.Search(fields=["astrology"])


def test_sec_filings_follow_the_fields_you_pick(tmp_path, monkeypatch) -> None:
    config = get_settings().model_copy(update={"data_dir": tmp_path})
    monkeypatch.setattr(search, "get_settings", lambda: config)
    assert set(form_d.FIELD_INDUSTRIES) == set(search.FIELDS)
    assert form_d.industries() == form_d.TECH
    search.save(search.Search(fields=["civil", "biomedical"]))
    assert {"Construction", "Biotechnology"} <= form_d.industries()
    assert "Computers" not in form_d.industries()
