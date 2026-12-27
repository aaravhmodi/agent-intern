import pytest

from internship_agent import lead_run
from internship_agent.config import get_settings


def test_one_source_failing_does_not_stop_the_other(tmp_path, monkeypatch) -> None:
    config = get_settings().model_copy(update={"data_dir": tmp_path})

    def broken(*args, **kwargs):
        raise ValueError("feed down")

    monkeypatch.setattr(lead_run, "find_funding_news", broken)
    monkeypatch.setattr(lead_run, "find_form_d_startups", lambda *a, **k: [1, 2])
    lead_run.start(config)
    assert lead_run._lock.acquire(timeout=10)
    lead_run._lock.release()
    result = lead_run.status()
    assert result["added"] == 2 and not result["running"]
    assert result["errors"] == ["Funding news: feed down"]
    with lead_run.busy(config), pytest.raises(ValueError):
        lead_run.start(config)
