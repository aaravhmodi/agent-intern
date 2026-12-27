"""What you are looking for: set from the dashboard, used in searches, scoring and emails.

The prompts and email templates are written for the default term. `tailor` swaps in yours;
`with_details` also tells the model what you said you want.
"""

import json
import re
from typing import Literal

from pydantic import BaseModel, Field

from internship_agent.config import get_settings

FieldName = Literal["software", "hardware", "electrical"]


class Search(BaseModel):
    fields: list[FieldName] = Field(default=["software"], min_length=1)  # which jobs are kept
    term: str = Field("Winter 2027", min_length=3, max_length=40)
    months: str = Field("January-April", max_length=40)
    role: str = Field("software engineering", min_length=2, max_length=60)
    details: str = Field("", max_length=1500)


DEFAULT = Search()


def load() -> Search:
    path = get_settings().data_dir / "search.json"
    if not path.is_file():
        return DEFAULT
    return Search.model_validate(json.loads(path.read_text(encoding="utf-8")))


def save(search: Search) -> Search:
    path = get_settings().data_dir / "search.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(search.model_dump_json(indent=2), encoding="utf-8")
    return search


def default_term() -> bool:
    """The hand-written date filters only make sense for the term they were written for."""
    search = load()
    return (search.term, search.months) == (DEFAULT.term, DEFAULT.months)


def tailor(text: str) -> str:
    """Replace the default term, months and role in a prompt or email template."""
    search = load()
    if search.term != DEFAULT.term:
        text = text.replace(DEFAULT.term, search.term)
    if search.months != DEFAULT.months:
        months = search.months or search.term
        text = re.sub(r"January[-\u2013]April|Jan[-\u2013]Apr", lambda _: months, text)
    if search.role != DEFAULT.role:
        text = re.sub(
            r"(?:software[-\s]+engineering|SWE)(\s+)(intern|co-op|student)",
            lambda match: f"{search.role}{match[1]}{match[2]}",
            text,
        )
    if search.fields != DEFAULT.fields:
        kind = " and ".join(search.fields)
        text = re.sub(r"software\s+and\s+AI(\s+)companies", lambda m: f"{kind}{m[1]}companies", text)
        text = re.sub(r"software(\s+)(engineers?)\b", lambda match: f"{kind}{match[1]}{match[2]}", text)
    return text


def with_details(instructions: str) -> str:
    """A system prompt, tailored, with what the candidate asked for."""
    details = load().details.strip()
    wanted = f"\n\nWHAT THE CANDIDATE IS LOOKING FOR, in their words:\n{details}" if details else ""
    fields = load().fields
    if fields != DEFAULT.fields:
        wanted = f"\n\nFIELDS THE CANDIDATE WANTS: {', '.join(fields)} roles." + wanted
    return tailor(instructions) + wanted
