"""The dashboard's "Send startup emails" button: preview a batch, then send what was approved.

Same picking as the scheduled batches (best-guess addresses first, then published shared
inboxes), but only when clicked, and only to the addresses shown in the preview.
"""

import threading
from collections.abc import Callable
from datetime import UTC, date, datetime
from typing import Any

from pydantic import BaseModel, Field

from internship_agent import db, profile
from internship_agent import search as looking
from internship_agent.config import Settings
from internship_agent.leads.emails import name_words
from internship_agent.leads.schemas import EmailStatus, Lead, Region, Segment
from internship_agent.workflows import (
    OUTREACH_SUBJECT,
    busy,
    guess_and_send,
    inbox_send,
    is_busy,
    outreach_body,
)

DAILY_LIMIT = 100  # first emails a day, the same ceiling as the five scheduled batches
_lock = threading.Lock()
_state: dict[str, Any] = {"running": False, "total": 0, "sent": 0, "failed": []}


class NotReady(ValueError):
    pass


class Filters(BaseModel):
    """Which startups a batch may include. The defaults include all of them."""

    stages: list[Segment] = []  # empty means any stage
    regions: list[Region] = []  # empty means anywhere
    min_fit: int = Field(0, ge=0, le=100)
    published_only: bool = False  # leave out guessed addresses

    def allows(self, lead: Lead) -> bool:
        return (
            (not self.stages or lead.segment in self.stages)
            and (not self.regions or lead.region in self.regions)
            and (not self.min_fit or (lead.fit is not None and lead.fit.score >= self.min_fit))
        )


def sent_today(settings: Settings) -> int:
    """First emails (not follow-ups) logged today, in local time."""
    today = date.today()
    return sum(
        1
        for record in db.read_log(settings, "sent-log")
        if record.get("at")
        and not record.get("followup")
        and datetime.fromisoformat(record["at"]).astimezone().date() == today
    )


def missing(settings: Settings) -> list[str]:
    """What still has to be set up before anything can be sent."""
    needed = []
    if not profile.CONFIGURED:
        needed.append("Fill in profile.toml (see profile.example.toml).")
    if not settings.gmail_ready:
        needed.append("Set GMAIL_ADDRESS and GMAIL_APP_PASSWORD in .env.")
    if not settings.resume_path.is_file():
        needed.append("Add your resume at data/resume.pdf.")
    return needed


def _describe(lead: Lead, address: str, name: str) -> dict[str, Any]:
    first = "team" if address == lead.company_email else (name_words(name) or ["there"])[0]
    greeting = f"{lead.company} team" if first == "team" else first
    published = address == lead.company_email or lead.email_status is EmailStatus.PUBLISHED
    return {
        "company": lead.company,
        "name": name,
        "address": address,
        "guessed": not published,
        "stage": lead.segment,
        "region": lead.region,
        "fit": lead.fit.score if lead.fit else None,
        "raised": lead.amount_usd,
        "about": lead.what_they_build,
        "body": outreach_body().format(first=greeting, company=lead.company),
    }


def _person(filters: Filters) -> Callable[[Lead], bool]:
    """People to email directly: with published_only, not those whose address is a guess."""

    def allows(lead: Lead) -> bool:
        published = lead.email_status is EmailStatus.PUBLISHED
        return filters.allows(lead) and (published or not filters.published_only)

    return allows


def preview(settings: Settings, limit: int, filters: Filters | None = None) -> dict[str, Any]:
    """Who a click would email, and each email, without sending or saving anything."""
    filters = filters or Filters()
    left = max(0, DAILY_LIMIT - sent_today(settings))
    limit = min(limit, left)
    people = []
    if limit:
        for lead, address in guess_and_send(settings, limit, where=_person(filters)):
            people.append(_describe(lead, address, lead.contact_name))
    if limit > len(people):
        taken = {person["company"] for person in people}
        inboxes = inbox_send(
            settings,
            limit - len(people),
            where=lambda lead: filters.allows(lead) and lead.company not in taken,
        )
        for lead in inboxes:
            people.append(_describe(lead, lead.email or "", "Company inbox"))
    return {
        "recipients": people,
        "subject": looking.tailor(OUTREACH_SUBJECT),
        "resume": settings.resume_path.name,
        "sender": settings.gmail_account("outreach")[0] if settings.gmail_ready else None,
        "left_today": left,
        "missing": missing(settings),
    }


def status() -> dict[str, Any]:
    return {**_state, "failed": list(_state["failed"])}


def _run(settings: Settings, approved: set[str], limit: int, filters: Filters) -> None:
    def log(line: str) -> None:
        if ": not sent (" in line:
            _state["failed"].append(line)

    try:
        with busy(settings):
            first = guess_and_send(
                settings, limit, send=True, only=approved, where=_person(filters), log=log
            )
            _state["sent"] = len(first)
            rest = approved - {address for _, address in first}
            if rest:
                _state["sent"] += len(
                    inbox_send(
                        settings, len(rest), send=True, only=rest, where=filters.allows, log=log
                    )
                )
    except Exception as error:  # shown in the dashboard rather than lost with the thread
        _state["failed"].append(f"Stopped early ({type(error).__name__}: {error})")
    finally:
        _state["running"] = False
        _state["finished"] = datetime.now(UTC).isoformat()
        _lock.release()


def start(
    settings: Settings, addresses: list[str], limit: int, filters: Filters | None = None
) -> dict[str, Any]:
    """Send to the approved addresses in the background; the page polls status()."""
    if needed := missing(settings):
        raise NotReady(" ".join(needed))
    approved = set(addresses)
    if not approved:
        raise NotReady("Nobody is selected.")
    if len(approved) > DAILY_LIMIT - sent_today(settings):
        raise NotReady(f"That would pass {DAILY_LIMIT} emails today.")
    if not _lock.acquire(blocking=False):
        raise NotReady("A batch is already sending.")
    if is_busy(settings):
        _lock.release()
        raise NotReady("Another job is running (perhaps a scheduled batch). Try again after it.")
    _state.update(running=True, total=len(approved), sent=0, failed=[], finished=None)
    threading.Thread(
        target=_run, args=(settings, approved, limit, filters or Filters()), daemon=True
    ).start()
    return status()
