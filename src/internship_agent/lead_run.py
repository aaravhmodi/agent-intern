"""Find new leads from the dashboard: funding news, then SEC Form D filings.

Nothing is emailed. Each new lead is scored against your resume, which uses OpenAI.
"""

import threading

from internship_agent.config import Settings
from internship_agent.workflows import busy, find_form_d_startups, find_funding_news, is_busy

_lock = threading.Lock()
_status: dict = {"running": False, "step": "", "added": 0, "errors": []}


def status() -> dict:
    return dict(_status, errors=list(_status["errors"]))


def start(settings: Settings, days: int = 7) -> dict:  # spans weekends and holidays
    if not _lock.acquire(blocking=False):
        raise ValueError("A lead search is already running")
    if is_busy(settings):
        _lock.release()
        raise ValueError("Another job is running; try again when it finishes")
    _status.update(running=True, step="Starting", added=0, errors=[])
    threading.Thread(target=_run, args=(settings, days), daemon=True).start()
    return status()


def _log(message: str) -> None:
    _status["step"] = message


def _run(settings: Settings, days: int) -> None:
    sources = (
        ("Funding news", lambda: find_funding_news(settings, days=14, log=_log)),
        ("SEC filings", lambda: find_form_d_startups(settings, days=days, log=_log)),
    )
    try:
        with busy(settings):
            for name, search in sources:
                _log(f"Reading {name}")
                try:
                    _status["added"] += len(search())
                except Exception as error:  # one source down must not stop the other
                    _status["errors"].append(f"{name}: {error}")
    finally:
        _status.update(running=False, step="Done")
        _lock.release()
