<div align="center">

<img src="docs/logo.svg" width="76" alt="">

# Intern Agent

**Finds internships worth your time and writes to the people behind them.**

It scores each lead against your resume, drafts and sends outreach, follows up, applies,<br>and tracks every reply. It also finds hackathons and events worth going to.

![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-web_search_+_structured_output-412991?style=flat-square)
![Postgres](https://img.shields.io/badge/Postgres-optional-336791?style=flat-square&logo=postgresql&logoColor=white)
![Sends email automatically](https://img.shields.io/badge/outreach_%2B_follow--ups-sent_automatically-b3261e?style=flat-square)
![Inbox tracking: read-only](https://img.shields.io/badge/inbox_tracking-read--only-0078D4?style=flat-square)
![Local-first](https://img.shields.io/badge/local--first-1f4d35?style=flat-square)

[What it does](#what-it-does) · [Read this first](#read-this-first) · [Set it up](#set-it-up) · [Use it](#use-it) · [How it works](#how-it-works) · [Full guide](#more)

<img src="docs/images/demo.gif" width="880" alt="Opening a startup to see its fit score and email draft, then prepared application answers and learned rules">

<sub>Every company and person shown is made up.</sub>

</div>

## What it does

Two agents and one dashboard, running on your own computer or home server.

<table>
<tr>
<td width="50%" valign="top">

**Scored against your resume**

Each recently funded startup or open posting gets a fit score, the reasons, and what to lead with.

<img src="docs/images/fit.png" alt="A startup's fit score and reasons">

</td>
<td width="50%" valign="top">

**Drafts, then sends**

Send one by hand, or connect Gmail and let scheduled batches and follow-ups send on their own.

<img src="docs/images/draft.png" alt="An email draft for a founder">

</td>
</tr>
<tr>
<td width="50%" valign="top">

**Prepares applications**

Answers for the real Greenhouse, Ashby or Lever form, written from your resume.

<img src="docs/images/application.png" alt="Prepared application answers">

</td>
<td width="50%" valign="top">

**Learns your rules**

"This one needs French, not applying" becomes a rule for every later lead.

<img src="docs/images/rules.png" alt="Rules learned from notes">

</td>
</tr>
</table>

It also reads your inboxes (read-only) into a job pipeline, and finds hackathons, conferences and networking events, including which ones pay for travel.

## Read this first

- **Once you connect Gmail and schedule it, it sends email and submits applications in your name by itself.** Read the drafts first. You are responsible for what it sends, including anti-spam law where you live (for example CASL in Canada).
- Some optional features automate sites such as LinkedIn, X or Discord, which may break their terms and get an account restricted.
- Keep the dashboard on localhost or a private network. It is not built to face the public internet.
- It was built for a Winter 2027 (January to April) search. That term is written into the prompts and filters: search the source for `Winter 2027` to change it.

## Set it up

You need Docker (or [`uv`](https://docs.astral.sh/uv/)), an OpenAI API key and your resume as a PDF.

```sh
git clone https://github.com/aaravhmodi/agent-intern && cd agent-intern
cp profile.example.toml profile.toml   # who you are and how to pitch you
cp .env.example .env                   # add your OpenAI key
cp /path/to/your-resume.pdf data/resume.pdf
docker compose up -d --build           # http://127.0.0.1:8765
```

Without Docker: `uv sync`, `uv run playwright install chromium`, then `uv run internship-agent dashboard`.

Optional: `data/candidate_context.md` (`candidate_context.md` without Docker) holds facts about your experience that your resume leaves out. The agent treats them as true.

## Use it

**1. Find leads.** In the dashboard, search for startups or big-company postings. Or from a terminal:

```sh
uv run internship-agent leads find-startups --stage early --stage mid --count 8
uv run internship-agent leads scrape-jobs
```

**2. Review.** Open a lead to see its fit, people, draft and application answers. Edit anything. Add a note to teach it what to skip.

**3. Send by hand.** **Send email** asks you to confirm with a second click. This needs Gmail connected.

**4. Connect Gmail (optional).** Turn on 2-Step Verification, create an [app password](https://myaccount.google.com/apppasswords), and set `GMAIL_ADDRESS` and `GMAIL_APP_PASSWORD` in `.env`.

**5. Automate (optional).** The timers in `systemd/` run the daily searches, email batches and follow-ups. They expect the folder at `~/projects/intern-agent`. Read [what each one sends](docs/GUIDE.md#automatic-emails-and-follow-ups) before enabling it. Without `--send`, the send commands only list who would be emailed.

## How it works

```mermaid
flowchart LR
  SRC[Job boards, funding news,<br/>event feeds, web search] --> S[(Database<br/>or data/)]
  S --> AI[OpenAI<br/>fit, drafts, answers]
  AI --> S
  S --> D[Dashboard :8765]
  S --> OUT[Gmail and<br/>application forms]
  IN[Your inboxes<br/>read-only] --> P[Job pipeline]
  P --> D
```

| Part | Where (`src/internship_agent/`) |
| --- | --- |
| Lead and event sources | `sources/`, `opportunities/` |
| Scoring and drafting | `ai.py`, `profile.py` |
| Sending, follow-ups, inbox tracking | `mailer.py`, `followup_run.py`, `mailbox.py`, `pipeline.py` |
| Applying in a saved browser | `applications/` |
| Dashboard | `dashboard/` |

Every send, browser and privacy rule is listed under [Safety and privacy](docs/GUIDE.md#safety-and-privacy).

## More

The [full guide](docs/GUIDE.md) covers every [dashboard view](docs/GUIDE.md#the-dashboard), [commands](docs/GUIDE.md#commands), [settings](docs/GUIDE.md#configuration), the [daily schedule](docs/GUIDE.md#every-day-on-the-server), storage and development.
