"""What you are looking for: set from the dashboard, used in searches, scoring and emails.

The prompts and email templates are written for the default term. `tailor` swaps in yours;
`with_details` also tells the model what you said you want.
"""

import json
import re

from pydantic import BaseModel, Field, field_validator

from internship_agent.config import get_settings

# Every field you can pick: its name, and what a job title has to say to count.
# Software has its own, finer filter in sources/simplify.py.
FIELDS: dict[str, tuple[str, str]] = {
    "software": ("Software", ""),
    "data": (
        "Data science & AI",
        r"data (?:scien|engineer|analy)|machine learning|\bml\b|\bai\b|"
        r"artificial intelligence|deep learning|computer vision",
    ),
    "computer": (
        "Computer & embedded",
        r"computer engineer|embedded|firmware|\bfpga\b|\bsoc\b|"
        r"computer architecture|device driver|kernel",
    ),
    "hardware": (
        "Hardware",
        r"hardware|\basic\b|\bfpga\b|\brtl\b|verilog|\bchip\b|silicon|\bpcb\b|"
        r"embedded|firmware|\bvlsi\b|design verification|digital design|analog",
    ),
    "electrical": (
        "Electrical",
        r"electrical|electronic|power (?:electronics|systems|engineer)|"
        r"circuit|analog|\brf\b|signal integrity|controls? engineer|avionics|\bpcb\b",
    ),
    "mechatronics": (
        "Mechatronics & robotics",
        r"mechatronic|robot|automation engineer|"
        r"controls? engineer|motion control|autonom",
    ),
    "mechanical": (
        "Mechanical",
        r"mechanical|mech\.? eng|thermal|\bhvac\b|fluid|\bcad\b|"
        r"product design engineer|powertrain",
    ),
    "aerospace": (
        "Aerospace",
        r"aerospace|aeronautic|avionics|propulsion|flight|spacecraft|"
        r"satellite|\bgnc\b",
    ),
    "automotive": ("Automotive", r"automotive|vehicle|powertrain|battery"),
    "systems": (
        "Systems design",
        r"systems? (?:design |integration )?engineer|systems design|"
        r"systems integration",
    ),
    "civil": (
        "Civil & structural",
        r"\bcivil\b|structural|geotechnical|transportation engineer|"
        r"construction engineer|bridge|water resources|municipal",
    ),
    "architectural": (
        "Architectural & building",
        r"architectural engineer|building (?:science|"
        r"systems|envelope)|\bhvac\b",
    ),
    "environmental": (
        "Environmental & energy",
        r"environmental|sustainability|wastewater|"
        r"water treatment|renewable|energy engineer|climate engineer",
    ),
    "chemical": (
        "Chemical & process",
        r"chemical (?:engineer|process)|process (?:engineer|"
        r"development)|polymer",
    ),
    "materials": (
        "Materials & metallurgy",
        r"materials? (?:engineer|scien)|metallurg|corrosion|"
        r"composites|polymer",
    ),
    "nanotechnology": (
        "Nanotechnology & photonics",
        r"nanotech|nanofab|semiconductor|cleanroom|"
        r"photonics|optic(?:s|al) engineer|thin film|device engineer",
    ),
    "biomedical": (
        "Biomedical",
        r"biomedical|biomechan|medical device|bioengineer|biotech|"
        r"bioprocess|tissue engineer",
    ),
    "industrial": (
        "Industrial & management",
        r"industrial engineer|management engineer|"
        r"operations engineer|supply chain engineer|process improvement|"
        r"continuous improvement|\blean\b|ergonom",
    ),
    "manufacturing": (
        "Manufacturing & quality",
        r"manufactur|production engineer|tooling|"
        r"quality engineer|test engineer|\bnpi\b",
    ),
    "mining": ("Mining & geological", r"(?<!data )\bmining\b|mine engineer|mineral|geolog"),
    "petroleum": (
        "Petroleum",
        r"petroleum|reservoir|drilling|oil (?:and|&) gas|pipeline integrity",
    ),
    "nuclear": ("Nuclear", r"nuclear|reactor|radiation"),
    "agricultural": ("Agricultural & food", r"agricultur|agtech|agronom|food (?:process|engineer)"),
}


def kind(fields: list[str]) -> str:
    """The fields in words, for prompts; many at once is just "engineering"."""
    if len(fields) > 3:
        return "engineering"
    return " and ".join(FIELDS[name][0].lower() for name in fields)


class Search(BaseModel):
    fields: list[str] = Field(default=["software"], min_length=1)  # which jobs are kept
    term: str = Field("Winter 2027", min_length=3, max_length=40)
    months: str = Field("January-April", max_length=40)
    role: str = Field("software engineering", min_length=2, max_length=60)
    details: str = Field("", max_length=1500)

    @field_validator("fields")
    @classmethod
    def known(cls, fields: list[str]) -> list[str]:
        if unknown := set(fields) - set(FIELDS):
            raise ValueError(f"unknown field: {', '.join(sorted(unknown))}")
        return fields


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


def _article(article: str | None, role: str) -> str:
    if not article:
        return ""
    return article[0] + ("n" if role[0].lower() in "aeiou" else "") + article[1:]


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
            r"(\b[Aa]\s+)?(?:software[-\s]+engineering|SWE)(\s+)(intern|co-op|student)",
            lambda match: _article(match[1], search.role) + f"{search.role}{match[2]}{match[3]}",
            text,
        )
    if search.fields != DEFAULT.fields:
        wanted = kind(search.fields)
        text = re.sub(
            r"software\s+and\s+AI(\s+)companies", lambda m: f"{wanted}{m[1]}companies", text
        )
        text = re.sub(
            r"software(\s+)(engineers?)\b", lambda match: f"{wanted}{match[1]}{match[2]}", text
        )
    return text


def with_details(instructions: str) -> str:
    """A system prompt, tailored, with what the candidate asked for."""
    details = load().details.strip()
    wanted = f"\n\nWHAT THE CANDIDATE IS LOOKING FOR, in their words:\n{details}" if details else ""
    fields = load().fields
    if fields != DEFAULT.fields:
        wanted = (
            f"\n\nFIELDS THE CANDIDATE WANTS: {', '.join(FIELDS[f][0] for f in fields)}." + wanted
        )
    return tailor(instructions) + wanted
