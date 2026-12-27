import pytest

from internship_agent import outreach_now, profile, workflows
from internship_agent.config import Settings
from internship_agent.leads.schemas import Lead, LeadKind, Region, Segment


def settings(tmp_path, **extra) -> Settings:
    (tmp_path / "resume.pdf").write_bytes(b"%PDF-1.4")
    return Settings(
        _env_file=None,
        data_dir=tmp_path,
        database_url=None,
        resume_path=tmp_path / "resume.pdf",
        gmail_address="me@gmail.com",
        gmail_app_password="app-password",
        **extra,
    )


def founder(company: str, domain: str) -> Lead:
    return Lead(
        kind=LeadKind.FOUNDER,
        company=company,
        contact_name="Sam Lee",
        company_url=f"https://{domain}",
        source_url=f"https://{domain}/news",
    )


def test_preview_sends_nothing_and_send_reaches_only_the_approved(tmp_path, monkeypatch) -> None:
    config = settings(tmp_path)
    store = workflows.lead_store(config)
    for company, domain in (("Acme", "acme.example"), ("Beta", "beta.example")):
        store.upsert(founder(company, domain))
    sent: list[str] = []
    monkeypatch.setattr(workflows, "send_email", lambda s, key, to, *a, **k: sent.append(to))
    monkeypatch.setattr(workflows.time, "sleep", lambda _: None)
    monkeypatch.setattr(profile, "CONFIGURED", True)

    found = outreach_now.preview(config, 20)
    assert {r["company"] for r in found["recipients"]} == {"Acme", "Beta"}
    assert sent == []
    assert all(lead.sent_to is None for lead in workflows.lead_store(config).load())

    approved = next(r["address"] for r in found["recipients"] if r["company"] == "Beta")
    outreach_now.start(config, [approved, "stranger@else.example"], 20)
    assert outreach_now._lock.acquire(timeout=10)  # released when the background send ends
    outreach_now._lock.release()
    assert outreach_now.status()["failed"] == []
    assert sent == [approved]
    assert outreach_now.status()["sent"] == 1


def test_cannot_send_before_setup(tmp_path, monkeypatch) -> None:
    monkeypatch.setattr(profile, "CONFIGURED", False)
    with pytest.raises(outreach_now.NotReady, match="profile.toml"):
        outreach_now.start(settings(tmp_path), ["a@b.example"], 20)


def test_filters_narrow_who_is_picked(tmp_path) -> None:
    config = settings(tmp_path)
    store = workflows.lead_store(config)
    early = founder("Acme", "acme.example")
    early.segment, early.region = Segment.EARLY, Region.CANADA
    mid = founder("Beta", "beta.example")
    mid.segment, mid.region = Segment.MID, Region.USA
    store.upsert(early)
    store.upsert(mid)

    def picked(**filters) -> set[str]:
        found = outreach_now.preview(config, 20, outreach_now.Filters(**filters))
        return {r["company"] for r in found["recipients"]}

    assert picked() == {"Acme", "Beta"}
    assert picked(stages=[Segment.MID]) == {"Beta"}
    assert picked(regions=[Region.CANADA]) == {"Acme"}
    assert picked(min_fit=50) == set()  # neither is scored
    assert picked(published_only=True) == set()  # both addresses would be guesses
