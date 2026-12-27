"""OpenAI calls. All output is parsed into Pydantic models before use."""

import warnings
from collections.abc import Callable
from datetime import date
from typing import Any, Literal

from openai import OpenAI
from pydantic import BaseModel, ConfigDict

from internship_agent import search as looking
from internship_agent.leads.schemas import (
    FitResult,
    Lead,
    LeadStatus,
    OutreachDraft,
    OutreachDraftResult,
    Preference,
    PreferenceEffect,
    Region,
    Segment,
)
from internship_agent.profile import PROFILE, fill

FIT_INSTRUCTIONS = fill("""\
You assess whether a company is a good fit for a Winter 2027 (January-April)
software-engineering intern, given the candidate's resume. The lead is either a startup that
recently raised (kind=founder) or a published internship posting (kind=posting). Be honest and
specific: cite concrete resume evidence and concrete facts about the company or posting.
Penalize weak overlap with the candidate's skills, roles that clearly need senior engineers or
a different season, and missing information. Never invent facts that are not in the input.
Score 0-100; verdict strong >= 75, possible 50-74, weak < 50.
Also classify company_segment: early = pre-seed/seed startup; mid = Series A-D or growth-stage
private startup; big = public company, large enterprise, bank, or established private company.
The candidate strongly prioritizes startups (early and mid stage) over big companies: when the
fit is otherwise comparable, score startups clearly higher. <<work_authorization>>
Do not lower the score for visa needs alone.
The candidate's own preferences are listed below with ids. Apply them: lower the score for
'downrank' rules, raise it for 'boost' rules, and list in violated_preference_ids every 'skip'
or 'downrank' rule this lead clearly breaks, based only on evidence in the input (for example,
the posting text says French is required). A requirement must be stated as required for this
role; company-wide boilerplate (e.g. "we may ask you to take a French proficiency test") does
not count. Do not guess; leave the list empty when unsure.

CANDIDATE PREFERENCES:
{preferences}""")

NOTE_INSTRUCTIONS = """\
You are the notes assistant in a candidate's internship-search dashboard. The candidate writes
short notes, optionally about the currently selected lead. Decide:
- lead_note: a concise, factual note to save on the selected lead, or null if no lead is
  selected or the message is not about it.
- status_change: "skipped" if they say they will not apply or are not interested; "applied"
  if they say they applied; "contacted" if they say they reached out; otherwise "none".
  Only change status when they clearly say so, and only when a lead is selected.
- new_preferences: general rules worth remembering for future leads, phrased as a rule
  ("Skip roles that require French", "Prefer early-stage AI startups"), with effect
  skip | downrank | boost. Only when the note implies a reusable preference. Do not duplicate
  existing preferences.
- reply: one or two short sentences telling the candidate what you saved or learned.
Never invent facts about the company.

EXISTING PREFERENCES:
{preferences}"""

# How the candidate wants to be pitched. Edit this to change every new draft.
# Based on what startup founders and forward-deployed-engineering (FDE) teams screen for:
# ownership, shipping to real users, measurable impact, working directly with
# non-technical stakeholders, and proof of work.
OUTREACH_FOCUS = (
    PROFILE["outreach_focus"].strip()
    + fill(
        "\n\nANGLE BY AUDIENCE (use the lead's segment and posting_title):\n"
        "- early/mid startups and founders: ownership and speed; show the candidate ships for real "
        "users without much direction. Under 100 words. Tie the core story to one specific thing "
        "the company builds.\n"
        "- forward-deployed, solutions, or applied-AI roles (title or company mentions them): lead "
        "with work done directly with non-technical stakeholders and AI in production, only if the "
        "notes show it.\n"
        "- big companies: name the posting, then the core story and one proof point mapped to the "
        "team."
        "\n\nRULES: Never mention visa, sponsorship, or work authorization in outreach. Claim "
        "nothing that is not in these notes or the resume. End the email with "
        '"Portfolio: <<portfolio>>" on its own line before the sign-off.'
    )
)

DRAFT_INSTRUCTIONS = (
    fill("""\
Write a short, genuine cold outreach from a <<school>> student about a Winter 2027
(Jan-Apr) software-engineering internship, addressed to contact_name (use "Hi <first name>,"
or "Hi there," if no name). THE GOAL OF EVERY MESSAGE IS TO GET A SHORT CALL. End every
message with one clear call ask: a 15-minute call (or quick chat) this week or next, at a time
that suits them, to talk about how the student could help the team this winter. Make it easy to
say yes: offer to work around their schedule, and do not ask them to read attachments first.
For kind=founder, reference one specific thing about what the company builds or its recent
raise, then ask for the call to discuss interning with them. For kind=posting, mention the
posting_title and that the student has applied or is applying, then ask for a brief call about
the team and role. Use only facts from the resume and the focus notes below. No flattery, no
buzzwords, no fabricated details, and never claim a call is already scheduled. The X DM must be
under 600 characters (write it even if there is no X handle) and also ask for a quick call.
The email must be under 150 words (100 for founders); its subject should signal the ask (for
example "15 min chat? <<school_short>> SWE intern for Winter 2027"). Sign off as <<first_name>>. The LinkedIn
connection note must be at most 180 characters (LinkedIn's hard limit is 200), one or two
short sentences ending with the call ask, with no line breaks and no links.

FOCUS NOTES:
""")
    + OUTREACH_FOCUS
)

ANSWER_INSTRUCTIONS = fill("""\
You prepare answers to a job application's questions for a <<school>> student
applying to a Winter 2027 (January-April, 4-month) software-engineering internship. Use only
facts from the resume and candidate context; map them to the requirements in the
posting text.
For each question index, return:
- answer: for long-text questions, 80-180 words, first person, concrete, leading with the
  most relevant verified experience or project and tying it to this role's requirements;
  for short text, a brief direct answer; for single-select, exactly one option text copied
  verbatim; for multi-select, option texts copied verbatim and separated by "; ";
  for yes/no, "Yes" or "No";
  for dates, the format the question asks for (e.g. MM/DD/YYYY), otherwise YYYY-MM.
- needs_user_input: true when the resume and candidate context do not contain
  the answer (for example a LinkedIn or GitHub URL, or any personal fact), with answer empty.
- note: at most one short sentence on what the answer draws on, or what the candidate must
  check.
Use candidate-confirmed facts in the candidate context when they differ from the resume.
Repository-verified projects in that context are valid evidence even when absent from the
resume. Select the strongest match for each question; do not repeat one example mechanically.
Never invent anything else.""")

STARTUP_SEARCH_INSTRUCTIONS = """\
Use web search to find startups that publicly announced a funding round between {start} and
{end}, based in {region_text}, at stage: {stages}. Prefer software and AI companies that could
use a software-engineering intern. {channel_text}
For each startup, report only facts stated in your sources: company, a named founder (prefer
the CTO or a technical co-founder) and their title, round, amount in USD if stated,
announcement date, source_url (a news article, press release, or the company's own blog or
announcement page that names the company and the founder), social_url (the founder's or
company's X or LinkedIn announcement post if you saw one, else null), x_handle (only if shown
in a source, else null), the company website if stated, one factual sentence on what they
build, and location. Skip any company you cannot back with a specific source_url. Exclude these
already-known companies: {exclude}."""

REGIONS: dict[Region, tuple[str, str, str]] = {
    # region: (country code, city, description with useful sources)
    Region.CANADA: (
        "CA",
        "Toronto",
        "Canada (especially Toronto, Waterloo, Montreal, Vancouver); good sources include "
        "BetaKit, The Logic, TechCrunch and company newsrooms",
    ),
    Region.USA: (
        "US",
        "San Francisco",
        "the United States (especially San Francisco, New York, Boston, Seattle, Austin); good "
        "sources include TechCrunch, Axios Pro Rata, Crunchbase News, Business Wire, PR Newswire "
        "and Y Combinator launches",
    ),
    Region.EUROPE: (
        "GB",
        "London",
        "Europe (UK, Germany, France, Netherlands, Nordics, Switzerland, Spain, Poland and "
        "elsewhere); good sources include Sifted, EU-Startups, Tech.eu, TechCrunch and company "
        "newsrooms",
    ),
}

CHANNELS: dict[str, str] = {
    "news": "Search startup funding news and press releases.",
    "x": "Search X (x.com) for founders' and companies' posts announcing a raise (for example "
    "'we raised', 'excited to announce our seed'), then find a news article, press release or "
    "company blog post confirming it to use as source_url.",
    "linkedin": "Search LinkedIn posts by founders announcing a raise or hiring their first "
    "engineers, then find a news article, press release or company blog post confirming the "
    "raise to use as source_url.",
}


PEOPLE_INSTRUCTIONS = fill("""\
Use web search to find people who work at {company} today and whom a <<school>>
student could ask about a Winter 2027 software-engineering internship there. Find up to {count}
different people, at least three if the sources allow, in different roles where you can. Who to
look for: {who}
Keep to those roles: nobody in sales, marketing, customer success, design, operations or an
advisory role. A shorter list, or an empty one, is better than a guess or the wrong role.
Prefer people with a <<school>> connection (alumni, former co-op students) when
there are any. Do not include {skip}.
For each person report only what a source states: name; their current title at the company;
linkedin_url (their linkedin.com/in/ profile, only if that exact URL appeared in a search
result, else null; never build one from a name); and source_url (the page showing they work
there in that role: the company's team or about page, a blog post, a news article, or their
LinkedIn profile). Leave out anyone you cannot back with a source_url and anyone who has left.""")

# The two people emailed at a big startup besides its CEO.
TEAM_CONTACTS = (
    "exactly one person who recruits (a technical or university recruiter, talent partner, "
    "or head of talent) and exactly one senior or staff software engineer. Nobody else."
)

# Who is worth a cold note depends on company size: a founder reads one at a seed-stage
# startup, not at a company with an engineering org and recruiters.
PEOPLE_BY_SEGMENT: dict[Segment | None, str] = {
    Segment.EARLY: "the founders, the CTO, and the first engineers (founding or software "
    "engineers).",
    Segment.MID: "an engineering manager or the head or VP of engineering; a technical or "
    "university recruiter (talent, people team); and software engineers on the team. This "
    "company is past seed stage, so leave out the CEO and the co-founders.",
    Segment.BIG: "a university or campus recruiter; the engineering manager of the team the "
    "role is on; and software engineers on that team. Leave out executives.",
}
PEOPLE_BY_SEGMENT[None] = PEOPLE_BY_SEGMENT[Segment.BIG]


class PersonFinding(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    role: str
    linkedin_url: str | None
    source_url: str


class PeopleFindings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    people: list[PersonFinding]


class StartupFinding(BaseModel):
    model_config = ConfigDict(extra="forbid")

    company: str
    founder_name: str
    founder_role: str
    round: str
    amount_usd: int | None
    announced_on: date
    source_url: str
    company_url: str | None
    what_they_build: str
    location: str
    social_url: str | None
    x_handle: str | None


class StartupFindings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    startups: list[StartupFinding]


class PreferenceDraft(BaseModel):
    model_config = ConfigDict(extra="forbid")

    rule: str
    effect: PreferenceEffect


class NoteResult(BaseModel):
    model_config = ConfigDict(extra="forbid")

    lead_note: str | None
    status_change: Literal["none", "skipped", "applied", "contacted"]
    new_preferences: list[PreferenceDraft]
    reply: str


def format_preferences(prefs: list[Preference]) -> str:
    if not prefs:
        return "none yet"
    return "\n".join(f"- [{p.id}] ({p.effect.value}) {p.rule}" for p in prefs)


def _lead_context(lead: Lead) -> str:
    return lead.model_dump_json(
        include={
            "kind",
            "company",
            "company_url",
            "what_they_build",
            "location",
            "hiring_signals",
            "source_url",
            "contact_name",
            "contact_role",
            "round",
            "amount_usd",
            "announced_on",
            "posting_title",
            "posting_url",
            "deadline",
            "segment",
            "region",
            "posting_text",
        },
        exclude_defaults=True,
        exclude_none=True,
    )


def assess_fit(
    client: OpenAI,
    model: str,
    resume: str,
    lead: Lead,
    prefs: list[Preference] | None = None,
    *,
    usage_callback: Callable[[Any], None] | None = None,
) -> FitResult:
    instructions = FIT_INSTRUCTIONS.format(preferences=format_preferences(prefs or []))
    response = client.responses.parse(
        model=model,
        max_output_tokens=1500,
        **({"reasoning": {"effort": "none"}} if model == "gpt-6-luna" else {}),
        input=[
            {"role": "system", "content": looking.with_details(instructions)},
            {"role": "user", "content": f"RESUME:\n{resume}\n\nLEAD:\n{_lead_context(lead)}"},
        ],
        text_format=FitResult,
    )
    if usage_callback and response.usage:
        usage_callback(response.usage)
    if response.output_parsed is None:
        raise ValueError("Model returned no fit assessment")
    return FitResult.model_validate(response.output_parsed.model_dump())


def draft_outreach(client: OpenAI, model: str, resume: str, lead: Lead) -> OutreachDraft:
    fit = lead.fit.model_dump_json() if lead.fit else "not assessed"
    response = client.responses.parse(
        model=model,
        max_output_tokens=3000,
        **({"reasoning": {"effort": "none"}} if model == "gpt-6-luna" else {}),
        input=[
            {"role": "system", "content": looking.with_details(DRAFT_INSTRUCTIONS)},
            {
                "role": "user",
                "content": f"RESUME:\n{resume}\n\nLEAD:\n{_lead_context(lead)}\n\nFIT:\n{fit}",
            },
        ],
        text_format=OutreachDraftResult,
    )
    if response.output_parsed is None:
        raise ValueError("Model returned no draft")
    return OutreachDraft.model_validate(response.output_parsed.model_dump())


def search_startups(
    client: OpenAI,
    model: str,
    start: date,
    end: date,
    stages: list[Segment],
    region: Region,
    channel: str,
    exclude: list[str],
    count: int,
    tools: list[dict[str, Any]] | None = None,
) -> tuple[list[StartupFinding], dict[str, int]]:
    """One search pass for a region and channel ("news", "x" or "linkedin").

    `tools` overrides the default OpenAI web search, e.g. Grok's x_search for the X channel.
    Returns the findings and the token usage.
    """
    stage_text = ", ".join(
        "pre-seed or seed" if s is Segment.EARLY else "Series A to D" for s in stages
    )
    country, city, region_text = REGIONS[region]
    default_tools: list[dict[str, Any]] = [
        {
            "type": "web_search",
            "user_location": {"type": "approximate", "country": country, "city": city},
        }
    ]
    with warnings.catch_warnings():
        # The OpenAI SDK warns when serializing tools it doesn't know (Grok's x_search).
        warnings.simplefilter("ignore")
        response = client.responses.parse(
            model=model,
            tools=tools or default_tools,  # type: ignore[arg-type]
            input=[
                {
                    "role": "system",
                    "content": looking.with_details(STARTUP_SEARCH_INSTRUCTIONS.format(
                        start=start,
                        end=end,
                        region_text=region_text,
                        stages=stage_text,
                        channel_text=CHANNELS[channel],
                        exclude=", ".join(exclude) or "none",
                    )),
                },
                {"role": "user", "content": f"Find up to {count} startups."},
            ],
            text_format=StartupFindings,
        )
    usage = response.usage
    tokens = {
        "input_tokens": usage.input_tokens if usage else 0,
        "output_tokens": usage.output_tokens if usage else 0,
    }
    if response.output_parsed is None:
        return [], tokens
    parsed = StartupFindings.model_validate(response.output_parsed.model_dump())
    return parsed.startups, tokens


def search_people(
    client: OpenAI,
    model: str,
    lead: Lead,
    segment: Segment | None,
    count: int = 5,
    who: str | None = None,
) -> list[PersonFinding]:
    """One web search for people at the lead's company, in roles that suit its size.

    `who` overrides the roles to look for.
    """
    company = f"{lead.company} ({lead.company_url})" if lead.company_url else lead.company
    role = f" The role: {lead.posting_title}." if lead.posting_title else ""
    response = client.responses.parse(
        model=model,
        tools=[{"type": "web_search"}],
        input=[
            {
                "role": "system",
                "content": looking.with_details(PEOPLE_INSTRUCTIONS.format(
                    company=company,
                    count=count,
                    who=(who or PEOPLE_BY_SEGMENT[segment]) + role,
                    skip=lead.contact_name or "anyone twice",
                )),
            },
            {"role": "user", "content": f"Find up to {count} people at {lead.company}."},
        ],
        text_format=PeopleFindings,
    )
    if response.output_parsed is None:
        return []
    return PeopleFindings.model_validate(response.output_parsed.model_dump()).people


def interpret_note(
    client: OpenAI, model: str, message: str, lead: Lead | None, prefs: list[Preference]
) -> NoteResult:
    context = _lead_context(lead) if lead else "No lead selected."
    status = lead.status.value if lead else "n/a"
    response = client.responses.parse(
        model=model,
        max_output_tokens=1000,
        **({"reasoning": {"effort": "none"}} if model == "gpt-6-luna" else {}),
        input=[
            {
                "role": "system",
                "content": NOTE_INSTRUCTIONS.format(preferences=format_preferences(prefs)),
            },
            {
                "role": "user",
                "content": f"SELECTED LEAD (status {status}):\n{context}\n\nNOTE:\n{message}",
            },
        ],
        text_format=NoteResult,
    )
    if response.output_parsed is None:
        raise ValueError("Model returned no interpretation")
    return NoteResult.model_validate(response.output_parsed.model_dump())


STATUS_FROM_NOTE = {
    "skipped": LeadStatus.SKIPPED,
    "applied": LeadStatus.APPLIED,
    "contacted": LeadStatus.CONTACTED,
}


class AnswerDraft(BaseModel):
    model_config = ConfigDict(extra="forbid")

    index: int
    answer: str
    needs_user_input: bool
    note: str


class AnswerDrafts(BaseModel):
    model_config = ConfigDict(extra="forbid")

    answers: list[AnswerDraft]


def prepare_answers(
    client: OpenAI,
    model: str,
    resume: str,
    lead: Lead,
    questions: list[tuple[int, str]],
    candidate_context: str = "",
    *,
    usage_callback: Callable[[Any], None] | None = None,
) -> list[AnswerDraft]:
    """Draft answers for (index, question description) pairs."""
    listing = "\n".join(f"[{i}] {text}" for i, text in questions)
    response = client.responses.parse(
        model=model,
        max_output_tokens=3000,
        **({"reasoning": {"effort": "none"}} if model == "gpt-6-luna" else {}),
        input=[
            {"role": "system", "content": looking.with_details(ANSWER_INSTRUCTIONS)},
            {
                "role": "user",
                "content": f"RESUME:\n{resume}\n\nCANDIDATE CONTEXT:\n{candidate_context}"
                f"\n\nPOSTING:\n{_lead_context(lead)}"
                f"\n\nQUESTIONS:\n{listing}",
            },
        ],
        text_format=AnswerDrafts,
    )
    if usage_callback and response.usage:
        usage_callback(response.usage)
    if response.output_parsed is None:
        raise ValueError("Model returned no answers")
    return AnswerDrafts.model_validate(response.output_parsed.model_dump()).answers


class CoverLetterDraft(BaseModel):
    model_config = ConfigDict(extra="forbid")

    cover_letter: str


def prepare_cover_letter(
    client: OpenAI,
    model: str,
    resume: str,
    candidate_context: str,
    lead: Lead,
    *,
    usage_callback: Callable[[Any], None] | None = None,
) -> str:
    """Write a tailored cover letter using only validated candidate and posting facts."""
    response = client.responses.parse(
        model=model,
        max_output_tokens=1000,
        **({"reasoning": {"effort": "none"}} if model == "gpt-6-luna" else {}),
        input=[
            {
                "role": "system",
                "content": (
                    "Write a concise, specific cover letter for a Winter 2027 software "
                    "engineering internship. Use only facts in the resume, candidate context, "
                    "and job posting. Include repository-verified projects from candidate "
                    "context when they fit the role, even if absent from the resume. Focus on "
                    "the strongest matching experience, particularly "
                    "early-stage startup experience when relevant. Do not invent experience, "
                    "metrics, availability, work authorization, or claims about the employer. "
                    "Use first person, natural language, and a professional greeting and sign-off. "
                    "Return only the letter text."
                ),
            },
            {
                "role": "user",
                "content": f"RESUME:\n{resume}\n\nCANDIDATE CONTEXT:\n{candidate_context}"
                f"\n\nPOSTING:\n{_lead_context(lead)}",
            },
        ],
        text_format=CoverLetterDraft,
    )
    if usage_callback and response.usage:
        usage_callback(response.usage)
    if response.output_parsed is None:
        raise ValueError("Model returned no cover letter")
    return CoverLetterDraft.model_validate(response.output_parsed.model_dump()).cover_letter
