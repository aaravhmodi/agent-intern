"""Who the agent writes as. Copy profile.example.toml to profile.toml and fill it in."""

import os
import tomllib
from pathlib import Path

_DEFAULTS = {
    "name": "Your Name",
    "first_name": "Your First Name",
    "school": "your university",
    "school_short": "University",
    "program": "software engineering",
    "city": "your city",
    "portfolio": "your-site.example",
    "citizenship": "not stated",
    "work_authorization": "No work authorization details were given; note visa needs as unknown.",
    "outreach_focus": "Use only the strongest verified facts from the resume.",
    "pitch": "I'm a student looking for a software engineering internship.",
}

PATH = Path(os.environ.get("PROFILE_PATH", "profile.toml"))
CONFIGURED = PATH.is_file()
PROFILE: dict[str, str] = _DEFAULTS | (
    tomllib.loads(PATH.read_text(encoding="utf-8")) if CONFIGURED else {}
)


def fill(text: str) -> str:
    """Replace <<key>> markers with profile values."""
    for key, value in PROFILE.items():
        text = text.replace(f"<<{key}>>", str(value).strip())
    return text
