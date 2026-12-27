"""Follow-ups to outreach emails that got no reply: who is due one, and what it says.

A follow-up goes out when FOLLOWUP_DAYS have passed since the last email to someone and
nothing has come back. There are only as many as there are TEMPLATES, so nobody gets a
third. The wording is fixed text, not written by a model, because it is sent without
being reviewed first.
"""

from datetime import datetime, timedelta

from internship_agent import search as looking
from internship_agent.leads.emails import name_words
from internship_agent.leads.schemas import Lead, LeadStatus
from internship_agent.profile import fill

# What each follow-up says, in order: the same plain reminder each time, no apologising.
# {first} is their first name and {company} the company.
TEMPLATES = (
    fill("""\
Hi {first},

Following up again on a Winter 2027 (Jan–Apr) software engineering internship at {company}.

Do you have 15 minutes to talk next week?

<<first_name>>"""),
) * 2
# For someone on a big tech team: about their team, no internship.
TEAM_TEMPLATE = fill("""\
Hi {first},

Following up on my note about {team}.

Do you have 15 minutes to talk next week?

<<first_name>>""")

# Addresses at these domains say nothing about a company, so a reply from someone else
# there is not a reply from the company.
FREE_MAIL = frozenset(
    {
        "gmail.com",
        "googlemail.com",
        "outlook.com",
        "hotmail.com",
        "live.com",
        "yahoo.com",
        "icloud.com",
        "me.com",
        "proton.me",
        "protonmail.com",
        "aol.com",
        "hey.com",
    }
)


def last_contact(lead: Lead) -> datetime | None:
    """When this person was last emailed: the first email or the latest follow-up."""
    times = [t for t in (lead.sent_at, *lead.followups) if t is not None]
    return max(times) if times else None


def next_followup(lead: Lead, wait_days: int) -> datetime | None:
    """When this person's next follow-up falls due, or None if none will go out."""
    if not lead.sent_at or not lead.sent_to or lead.status is LeadStatus.SKIPPED:
        return None
    if lead.replied_at is not None or lead.followups_stopped:
        return None
    if len(lead.followups) >= len(TEMPLATES):
        return None
    contacted = last_contact(lead)
    return contacted + timedelta(days=wait_days) if contacted else None


def is_due(lead: Lead, now: datetime, wait_days: int) -> bool:
    """Whether a follow-up should go out now, before checking the inbox for a reply."""
    due = next_followup(lead, wait_days)
    return due is not None and now >= due


def first_name(lead: Lead) -> str:
    """Who a follow-up greets: their first name, or the team at a shared inbox."""
    name = name_words(lead.contact_name or "")
    if not name or (lead.sent_to and lead.sent_to == lead.company_email):
        return f"{lead.company} team"
    return name[0]


def followup_body(lead: Lead) -> str:
    """The text of this lead's next follow-up."""
    template = looking.tailor(TEAM_TEMPLATE if lead.team else TEMPLATES[len(lead.followups)])
    return template.format(first=first_name(lead), company=lead.company, team=lead.team)


def reply_subject(original: str) -> str:
    subject = original.strip()
    return subject if subject.lower().startswith("re:") else f"Re: {subject}"


def company_domain(address: str) -> str | None:
    """The company's mail domain, or None when the address is at a free mail provider."""
    domain = address.rsplit("@", 1)[-1].strip().lower()
    return None if not domain or domain in FREE_MAIL else domain
