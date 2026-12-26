> The full reference. For setup and a quick tour, start at the [README](../README.md).

<div align="center">

# Winter 2027 Internship & Opportunity Agent

**Finds the internships worth your time, scores each against your resume, emails the people behind them on its own,<br>
follows up when nobody replies, applies, and tracks every reply through a job pipeline. It also finds the<br>
hackathons, conferences and events worth going to.**

![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-web_search_+_structured_output-412991?style=flat-square)
![Postgres](https://img.shields.io/badge/Postgres-optional-336791?style=flat-square&logo=postgresql&logoColor=white)
![Sends email automatically](https://img.shields.io/badge/outreach_%2B_follow--ups-sent_automatically-b3261e?style=flat-square)
![Inbox tracking: read-only](https://img.shields.io/badge/inbox_tracking-read--only-0078D4?style=flat-square)
![Local-first](https://img.shields.io/badge/local--first-1f4d35?style=flat-square)

[What it does](#what-it-does) · [Automatic emails](#automatic-emails-and-follow-ups) · [How it fits together](#how-it-fits-together) · [Dashboard](#the-dashboard) · [Internship agent](#internship-agent) · [Job pipeline](#job-pipeline) · [Opportunity agent](#opportunity-agent) · [Safety](#safety-and-privacy) · [Setup](#set-up) · [Commands](#commands)

<img src="images/demo.gif" width="900" alt="Opening a startup to see its fit score and email draft, then a posting's prepared application answers, then the learned rules">

<sub>A startup's fit and draft, a posting's prepared answers, and the rules learned from notes. Every company and person shown is made up.</sub>

</div>

## Read this first

- **It can send email and submit applications in your name, on its own, once you schedule it.** Read
  the drafts before you connect Gmail or enable any timer. You are responsible for what it sends,
  including anti-spam law where you live (for example CASL in Canada).
- Some optional features automate sites such as LinkedIn, X or Discord, which may break their terms
  and get an account restricted.
- The dashboard is not built to face the public internet. Keep it on localhost or a private network.
- It was built for a Winter 2027 (January to April) search. That term is still written into the
  prompts and filters; search the source for `Winter 2027` to change it.

## Set up

```sh
git clone https://github.com/aaravhmodi/agent-intern && cd agent-intern
cp profile.example.toml profile.toml   # who you are and how to pitch you
cp .env.example .env                   # OpenAI key, optional Gmail app password
cp /path/to/your-resume.pdf data/resume.pdf
docker compose up -d --build           # http://127.0.0.1:8765
```

Without Docker: `uv sync`, `uv run playwright install chromium`, `uv run internship-agent dashboard`.

Optionally add `data/candidate_context.md` (`candidate_context.md` without Docker) with facts about your experience that the resume
does not say. The agent treats it as true.

The files in `scripts/` and `systemd/` schedule the daily jobs on Linux. They expect the folder at
`~/projects/intern-agent`. Check what each one sends before enabling it.

## What it does

A local-first assistant for a Winter 2027 (January–April) software-engineering internship
search. It runs on a home server with one dashboard and two agents.

| | What it does |
|---|---|
| **Internship agent** | Finds recently funded startups and open postings, scores each against the resume, finds the right people, **emails them automatically and follows up automatically**, applies to complete Greenhouse / Ashby / Lever forms daily, and tracks every reply, bounce, interview and rejection from both Gmail inboxes in the [job pipeline](#job-pipeline). |
| **Opportunity agent** | Finds hackathons, tech conferences, research venues and networking events. It checks each for location, travel paid, effort and fit, picks sponsored hackathons you can realistically enter, applies or RSVPs where the site allows, and plans research and talk submissions from your real work. |
| **Shared** | A calendar of every deadline, event and follow-up, and **Ask**, a chat that knows your resume, website and GitHub. |

<table>
<tr>
<td width="33%" valign="top">

**Scored against the resume**

Each lead gets a fit score, the reasons for it, and what to lead with.

<img src="images/fit.png" alt="A startup's fit score, reasons and talking points">

</td>
<td width="33%" valign="top">

**Drafts, sent for you**

In the dashboard, Send needs a second confirming click. Connect Gmail and the scheduled batches send the drafts on their own.

<img src="images/draft.png" alt="An email draft and LinkedIn connection note for a founder">

</td>
<td width="33%" valign="top">

**Application answers, prepared**

Written from the resume for a posting's real form, then submitted in a saved browser session.

<img src="images/application.png" alt="Prepared answers to a posting's application questions, one marked as needing the applicant">

</td>
</tr>
</table>

**Recently funded startups first.** Web search finds funding rounds from the last 60 days in
Canada, the USA and Europe. A result is kept only if its cited article loads and names both the
company and the founder.

<p align="center"><img src="images/startups.png" width="720" alt="Startups listed by fit score, with round, amount, date and founder"></p>

**It learns from your notes.** "This one needs French, not applying" becomes a rule, and every
later lead is scored against it.

<p align="center"><img src="images/rules.png" width="720" alt="Rules learned from notes: two skip rules and one boost rule"></p>

## Automatic emails and follow-ups

**This agent can send email by itself once Gmail is connected.** With Gmail connected it sends
**200+ emails a day autonomously, without you lifting a finger**: up to 100 first emails, 10
coffee-chat asks, and up to 150 follow-ups (25 a run, six runs a day). With extra runs on top
of the schedule it has sent **350+ in a single day**. It then reads the
responses back into the [job pipeline](#job-pipeline). **From the first reply on, it's all
manual:** the agent stops emailing that person, and answering, scheduling and interviewing are
up to you.

There are two ways mail goes out:

| Mode | Needs a click? | How |
|---|---|---|
| **Dashboard** | Yes: **Send email**, then a second confirming click | You open a lead, edit the draft and send that one email |
| **Agent (automatic)** | No | Connect a Gmail account and the scheduled batches and follow-ups send on their own |

**Connecting Gmail:** turn on 2-Step Verification, create an
[app password](https://myaccount.google.com/apppasswords), and set `GMAIL_ADDRESS` and
`GMAIL_APP_PASSWORD` in `.env` (optionally `OUTREACH_GMAIL_ADDRESS` and
`OUTREACH_GMAIL_APP_PASSWORD` for a separate outreach inbox, so bounces stay off your main one).
Without them the agent can still find leads and write drafts, but only you can send, one at a
time from the dashboard. Follow-ups additionally need `FOLLOWUPS_ENABLED=true`.

With Gmail connected, systemd timers on the home server run the email batches and follow-ups on
a schedule, from the outreach inbox when set, and the replies come back into the
[job pipeline](#job-pipeline).

```mermaid
flowchart LR
  FIND[Find leads<br/>and people] --> SCORE[Score fit<br/>and draft]
  SCORE --> BATCH[Scheduled email batch<br/>sends automatically]
  BATCH --> WAIT{Reply within<br/>5 days?}
  WAIT -->|no| FU[Automatic follow-up<br/>same thread, max 2]
  FU --> WAIT
  WAIT -->|yes| PIPE[Job pipeline<br/>reply · interview · offer]
  PIPE --> MANUAL([All manual from here:<br/>you reply and schedule])
  BATCH -.->|bounce| RETRY[Retry next address<br/>format]
  RETRY --> BATCH
```

| What goes out on its own | When (Toronto) | Limits |
|---|---|---|
| **First outreach**: founders and people at startups, best-guess address format, then published shared inboxes (careers@, jobs@) as a top-up | 3:30 AM Europe · 9:00 AM Toronto · 10:30 AM New York · 1:00 PM San Francisco · 3:30 PM others | 20 per batch, **100 a day at most**; up to 3 people per company; bounced guesses retry with the next format |
| **Coffee-chat asks** to big tech people about their team (no internship) | Weekdays 10:00 AM | 10 a day, one company at a time, each person once; Meta and Amazon skipped |
| **Follow-ups** | Weekdays 9:30 AM (n8n) and 11 AM · 1 · 3 · 5 · 7 PM (systemd) | After 5 days with no reply, **at most twice** per person, up to `FOLLOWUP_DAILY_LIMIT` (25) a run |

How it decides:

- **Who gets emailed:** leads that have a drafted email and were never emailed. A lead is never
  emailed twice by a batch, and a company where someone already replied is skipped.
- **Follow-ups:** sent as a reply in the same thread with fixed wording (not written by AI, because
  nobody reviews it first). They go out only with `FOLLOWUPS_ENABLED=true`, and never to someone
  who replied or whose address bounced. Replies and bounces are checked in both inboxes first.
- **What stops it:** a reply, a bounce, the second follow-up, or switching the timer off.
- **After a reply it's all manual.** The agent records the reply, moves the company on the
  pipeline board and pushes it to your phone, but it never answers anyone. You take the
  conversation from there.

**Turning it off**

```text
systemctl --user disable --now internship-email-batch-<area>.timer   # one outreach batch
systemctl --user disable --now internship-team-send.timer            # coffee-chat asks
systemctl --user disable --now internship-followups.timer            # systemd follow-ups
# and remove FOLLOWUPS_ENABLED=true from .env to stop follow-ups from n8n too
```

Without `--send`, `leads guess-send`, `inbox-send`, `team-send` and `followups` only list who
would be emailed.

## How it fits together

```mermaid
flowchart LR
  subgraph Internship sources
    SIM[SimplifyJobs<br/>off-season list]
    BOARDS[Job boards<br/>Greenhouse · Ashby · Lever]
    WEB[Web search and X<br/>recent funding rounds]
    FORMD[SEC Form D<br/>filings]
  end
  subgraph Opportunity sources
    FEEDS[Devpost · MLH<br/>confs.tech · ccfddl]
    EVENTS[Web search<br/>Luma · Meetup · LinkedIn]
  end
  SIM & BOARDS & WEB & FORMD & FEEDS & EVENTS --> STORE[(Postgres<br/>database)]
  STORE --> AI[Fit, drafts, answers,<br/>event checks, strategies]
  AI --> STORE
  STORE --> BROWSER[Saved browser<br/>applies & RSVPs]
  STORE --> SEND[Gmail SMTP<br/>200+ emails/day sent automatically<br/>outreach + follow-ups]
  SEND --> GMAIL
  GMAIL[Both Gmail inboxes<br/>replies read, read-only] --> PIPE[Job pipeline]
  PIPE --> YOU2([You reply by hand])
  PIPE --> STORE
  STORE --> DASH[Dashboard<br/>FastAPI · :8765]
  BROWSER & PIPE --> NTFY[ntfy push to phone]
```

| Part | Where | What it does |
|---|---|---|
| Internship sources | `sources/simplify.py`, `sources/startup_jobs.py`, `sources/startups.py`, `sources/form_d.py`, `x_search.py` | Postings, recently funded startups and Form D founders; every lead keeps its source URL |
| Opportunity sources | `opportunities/feeds.py`, `opportunities/run.py` | Hackathon, conference and research-deadline feeds, plus a cited web search for events |
| Storage | `db.py`, `leads/store.py`, `opportunities/store.py` | One `(id, key, data jsonb)` table per kind in the shared `projects` Postgres database (`DATABASE_URL`); files in `data/` without it |
| AI | `ai.py`, `opportunities/ai.py`, `chat.py` | OpenAI structured output, validated by Pydantic: fit, drafts, application answers, event checks, submission strategies, the Ask chat |
| Browser | `applications/browser.py`, `opportunities/apply.py`, `opportunities/browser.py` | Playwright in a saved profile: job forms, event registrations and RSVPs, sign-ins |
| Mail | `mailer.py`, `mailbox.py`, `followup_run.py`, `pipeline.py` | Automatic sending and follow-ups, manual sends, and read-only inbox tracking |
| Dashboard | `dashboard/app.py`, `dashboard/index.html`, `dashboard/dashboard.css` | Every view below; local or Tailscale only |
| Calendar | `agenda.py` | Deadlines, event dates and follow-ups from both agents, and the `.ics` export |

### System architecture

Where each piece runs, and what talks to what. Everything on the server is reachable only over
Tailscale; the agent reads your inboxes, and sends outreach and follow-ups itself on a schedule.

```mermaid
flowchart TB
  YOU([You<br/>browser or phone])
  subgraph TS[Tailscale network]
    subgraph SERVER[Home server · Docker Compose]
      DASH[dashboard container<br/>FastAPI :8765 + CLI<br/>internship-agent]
      PG[(Postgres<br/>projects db<br/>intern_agent_* tables)]
      N8N[n8n<br/>reply alerts · follow-ups]
      SYSD[systemd timers<br/>2:00 apply · 7:30/12:00 lead search · 5 auto-send email batches<br/>9:30 PM scrape · 2 h inbox check]
      BROWSER[Playwright<br/>saved browser profile]
    end
  end
  SYSD -->|docker compose exec| DASH
  N8N -->|HTTP| DASH
  DASH <--> PG
  DASH --> BROWSER
  YOU -->|dashboard, Send, Calendar .ics| DASH
  subgraph EXT[External services]
    SRC[Job boards · Simplify · SEC Form D<br/>Devpost · MLH · Luma]
    OPENAI[OpenAI + web search]
    XAI[xAI Grok x_search]
    GMAIL[Gmail ×2<br/>main + outreach<br/>IMAP read · SMTP send]
    OUTLOOK[Outlook / M365<br/>read-only MCP]
    NTFY[ntfy push]
    SITES[Employer application forms<br/>event registration pages]
  end
  DASH --> SRC & OPENAI & XAI & OUTLOOK
  DASH <--> GMAIL
  DASH --> NTFY --> YOU
  BROWSER --> SITES
  GH[GitHub main] -->|push deploys<br/>within a minute| SERVER
```

### Every day on the server

This is the schedule the `systemd/` timers give you on a server you run.

| When (Toronto) | What | How |
|---|---|---|
| 2:00 AM | Attempt every eligible open posting one at a time, lowest fit first; one that fails is logged and skipped (Greenhouse, Ashby, Lever; CAPTCHA and incomplete forms are skipped) | `scripts/run-daily-applications.sh` (systemd) |
| 7:30 AM · 12:00 PM | Find more people to email: new raises (`find-startups`, `funding-news --days 7`) → a recruiter and a senior engineer at up to 30 startups that raised $1M+ and have one contact so far (`team-contacts`) → their published addresses (`site-emails`) | `scripts/run-lead-search.sh` (systemd `internship-lead-search`) |
| Mondays 7:00 AM | Coffee chats: find engineers on named backend, infrastructure and data teams at big tech (`big-tech-teams`) and draft each a note; drafts only | `scripts/run-team-search.sh` (systemd `internship-team-search`) |
| Weekdays 10:00 AM | Email up to 10 of those drafted people a 15-minute coffee-chat ask about their team (no internship), one company at a time, each person once. Meta and Amazon are skipped (their guessed addresses mostly bounce), as is any team not about backend, infrastructure or data. `leads team-send` lists who without `--send` | `scripts/run-team-send.sh` (systemd `internship-team-send`) |
| 3:30 AM · 9:00 AM · 10:30 AM · 1:00 PM · 3:30 PM | Five email batches from the outreach Gmail (best-guess address format, retrying bounced guesses with the next format and up to 3 people per company; if a batch has fewer founders than its size, it tops up from startups' published shared inboxes, then a hub batch from the others pool): **Europe** 20, **Toronto** 20, **New York** 20, **San Francisco** 20 (10 AM there), then **others** 20, split evenly across Europe, Canada and the USA outside those hubs. 100 a day at most. A lead goes in a hub batch by its location text; Europe is by its region | `scripts/run-email-batch.sh <area>` (systemd `internship-email-batch@<area>`) |
| 9:30 PM | End of day: skip expired postings → scrape postings → Form D founders → find published emails → refresh opportunity feeds (+ event search on Mondays) → check 10 events → pick hackathons → apply to events marked Interested | `scripts/run-daily-job-scrape.sh` (systemd) |
| Every 2 hours | Record replies and bounces in both inboxes; push new outreach replies | `leads followups --check-only` (systemd `internship-inbox-check`) |
| Every 30 min | Scan both inboxes into the Job pipeline; push assessments, interviews, offers | Inside the dashboard |
| Each new email | Push replies to the main inbox | n8n ([`n8n/README.md`](../n8n/README.md)) |
| Weekdays 9:30 AM | Follow-ups to people with no reply after 5 days, at most twice (only with `FOLLOWUPS_ENABLED=true`) | n8n |
| 11 AM · 1 · 3 · 5 · 7 PM | More follow-ups from the same queue, up to `FOLLOWUP_DAILY_LIMIT` each run, so the backlog keeps draining | `scripts/run-followups.sh` (systemd `internship-followups`) |
| When any job above fails | Push "Failed: <job>" with its last log lines to your phone | `OnFailure=` → `scripts/notify-failure.sh` (systemd `internship-failure@`) |

Long jobs share one lock and queue behind each other (waiting up to 6 hours), so two never use
the saved browser at once.

## The dashboard

```text
uv run internship-agent dashboard        # http://127.0.0.1:8765
```

| Section | View | What's there |
|---|---|---|
| Start | **Home** | The landing page: a greeting and headline, key numbers for both agents, a door into each section, the latest from your inboxes, what closes soon |
| Both agents | **Today** | What needs you now: replies and interviews, events that stopped at a check or sign-in, what closes within 7 days, picks queued for tomorrow, follow-ups due |
| | **Calendar** | Apply-by dates, deadlines, event days and follow-ups on a month grid ([more](#calendar)) |
| Internship agent | **Job pipeline** | Funnels, trends, takeaways and a board of every company by how far it got; drag a card to another column ([more](#job-pipeline)) |
| | **Startups** · Early · Mid | Recently funded startups by fit |
| | **Big companies** | Open postings from the SimplifyJobs list |
| | **Applied · Contacted · Skipped** | Your pipeline as lists |
| | **All leads** | Every lead, where it was found (SEC Form D, X, a job board...), the address emailed, and whether it bounced, got a reply or a no. **Download as CSV** saves them for Excel, filtered by outcome, type and source, with the columns you pick |
| | **Your rules** | Rules learned from your notes |
| Opportunity agent | **Hackathons · Tech conferences · Research venues · Networking** | Everything found, soonest first, with travel / fit / effort badges once checked |
| | **Travel paid ✈** | Events that pay some or all of your way |
| | **Picked for you ★** | Hackathons picked and applied to for you |
| | **Interested & registered · Skipped** | Your plans |

**Every panel folds away** from its heading and resizes from its corner; the dashboard remembers both.

**Every view is a page with its own address**, and so is every item in it: `/#/jobs`,
`/#/picked/<event>`, `/#/jobs/<company>`. Back and forward work, and a page can be bookmarked. Push
notifications link to the most specific one: a push about one interview opens that company; one
about several things opens the right list; a mix opens **Today**. Set `DASHBOARD_URL` for the
links to work (the n8n workflows use `INTERN_AGENT_URL`).

**The site frame.** A top bar holds the menu toggle, breadcrumbs and a **Details** toggle. The
left menu collapses completely, and each of its sections (Internship agent, Opportunity agent,
Both agents) folds on its own, though the section holding the page you're on stays open. The
details panel collapses too, giving lists and charts the full width, and reopens when you pick
something. Home hides the panel. Your choices are remembered in the browser.

**On a phone** there's a bottom tab bar (Today, Jobs, Events, Calendar, More) with the full menu
behind More, and a selected item opens full screen with a Close button.

Select anything for its detail panel. Leads show fit, people, drafts, application answers and
an **Inbox** timeline; events show "Is it worth going?", the application result and a
submission strategy.

**Notes** (bottom of the side panel). Type why you're skipping something or what you want more
of, for example "this one needs French, not applying". With a company selected, the note is
saved on it, and its status changes if you say you skipped, applied or reached out. Reusable
notes become rules ("Skip roles that require French", "Prefer early-stage AI startups"), applied
whenever leads are scored. A rule can lower or raise a score, or auto-skip a lead that clearly
breaks it; company-wide boilerplate doesn't count. "Re-check to-do leads" re-scores everything.

**Ask ✦** (bottom right) is a chat that knows you; see [Ask](#ask).

## Internship agent

### Finding leads

- **Startups** (early = pre-seed/seed, mid = Series A–D) are the priority. "Search for startups"
  runs OpenAI web search for funding rounds from the last 60 days in `SEARCH_REGIONS`, through
  funding news, X posts (Grok's `x_search` when `XAI_API_KEY` is set) and LinkedIn posts. A
  result is kept only if its cited article loads and names both the company and the founder.
  Each new startup's public job board is checked for open intern and co-op roles.
- **Big companies:** open Winter 2027 postings from the public
  [SimplifyJobs off-season list](https://github.com/SimplifyJobs/Summer2027-Internships/blob/dev/README-Off-Season.md).
  "Mark applied" tops the open list back up to `TARGET_OPEN_POSTINGS` (15); postings you
  applied to or skipped are never re-added.
- **Deadlines:** when scoring a posting reads its description and it states a dated deadline
  ("Apply by November 30, 2026"), that date is saved and shows on the [calendar](#calendar) as
  "Apply: company". Each scrape skips open postings already past their deadline, with an
  "Expired" note, so they leave the open list and calendar but aren't found and added again.
  Postings you applied to or emailed are left alone.
- **SEC Form D** (`leads form-d`): the SEC's free daily index of Form D filings, keeping US tech
  companies incorporated in the last five years that raised $250K–$50M. The signing officer is
  the contact. The website is found without AI by trying likely domains, and counts only if it
  names someone on the filing or the legal name. Runs after the morning scrape over the last
  three days; `--days 365 --min-usd 5000000` backfills a year of midsize raises.
- **Founders on X** (`/find-founders 10 AI infra` in Claude Code): reads X search, founder
  profiles and funding news read-only through Claude in Chrome, writes
  `data/leads-inbox.json`, then `leads import` / `score` / `draft-all`.
- **People** ("Find people", automatic for new startups): about five more people at the company,
  chosen by its size. That means founders and first engineers early; engineering managers,
  recruiters and engineers mid-stage; campus recruiters and the team at a big company. Each
  needs a source page naming them and the company. `leads team-contacts` adds a recruiter and a
  senior engineer at every startup that raised $15M+.

### Scoring

Fit 0–100 against the resume (`RESUME_PATH`) and `candidate_context.md`,
with reasons, concerns and talking points, using `OPENAI_MODEL` (default `gpt-6-luna`). Scoring
reads each posting's description so rules like "requires French" can be checked. Token counts,
never prompt content, are logged to `openai_usage`.

### Outreach

- **Automatic sending** (needs Gmail connected). The scheduled batches send the drafts without a click; see
  [Automatic emails and follow-ups](#automatic-emails-and-follow-ups) for the schedule and limits.
- **Send email** in the dashboard always needs a click: it sends one draft after a second confirming click. A
  guessed address needs "I've checked this address" ticked, and a lead is never emailed twice
  unless you choose "Send again".
- **Addresses.** `leads site-emails` reads each startup's own pages for addresses at its domain;
  a published address with the person's name replaces a guess. `leads guess-send --limit 20`
  lists the format most likely to reach each founder (`first@`, `first.last@`, …), learned
  from past deliveries and bounces, and emails only with `--send`. People at the same company
  are emailed only once the CEO's guess, or any published personal address there, has proven
  the format. A format that bounced there is never tried again, and a shared careers inbox is
  the fallback after two bounces.
- **Company inboxes.** `leads inbox-send --limit 20` emails startups' published shared inboxes
  (careers@, jobs@, … hiring ones first), each as its own lead greeting "{company} team",
  skipping companies where someone already replied. It also only lists without `--send`.
- **Two inboxes.** New outreach goes from `OUTREACH_GMAIL_ADDRESS` when set, so bounces stay off
  the main Gmail.
- **Follow-ups are automatic.** They go out after 5 days without a reply, at most twice, as a
  reply in the same thread with fixed wording, only with `FOLLOWUPS_ENABLED=true`. They never go
  to someone who replied or whose address bounced.
- **LinkedIn and X:** the dashboard copies the connection note or DM and opens the profile; you
  send it.

### Applications

Run `uv run playwright install chromium`, then `uv run internship-agent leads browser-login` once
to sign in to the job sites you use.

- **Daily:** answers and a cover letter are prepared from the posting's real form. Personal
  answers come from the answer bank and the rest are written by AI. Then 20 complete Greenhouse,
  Ashby and Lever forms a day are submitted, lowest fit first, skipping terms outside
  January–April (`--skip-strong` leaves strong fits for you).
- **Auto-apply** on one job applies even outside January–April, rewriting the term, dates and
  cover letter to match.
- **Proof:** **✓ Submitted** shows the time, the employer's own confirmation line and a
  screenshot of their confirmation page. Anything not confirmed is `uncertain` and never retried
  on its own. "Wasn't submitted, allow retry" reopens it once you've checked. A Greenhouse
  emailed security code is read from Gmail.
- **Left for you:** Workday, CAPTCHA pages, unsupported sites, forms with missing required
  answers, and anything needing a transcript.

### Job pipeline

The job pipeline is the whole path a company takes through the agent, from first discovery to an
offer or a no. Most of it runs without you.

**1. Lead stages** (the status stored on each lead):

| Status | Meaning | Who moves it |
|---|---|---|
| `new` | Found from a source (startup news, X, SEC Form D, a job board, the SimplifyJobs list) with its source URL | Agent |
| `scored` | Fit 0–100 against the resume, with reasons, concerns and talking points; your rules applied | Agent |
| `drafted` | Email draft, LinkedIn note and, for postings, application answers and a cover letter are ready | Agent |
| `contacted` | An email went out: **automatically** by a scheduled batch, or by hand from the dashboard | Agent, or you |
| `applied` | A Greenhouse, Ashby or Lever form was submitted and confirmed, or you marked it applied | Agent, or you |
| `skipped` | A rule auto-skipped it, the posting expired, or you skipped it | Agent, or you |

**2. Automatic actions on each lead**

1. **Email** goes out in a scheduled batch ([schedule and limits](#automatic-emails-and-follow-ups)).
2. **Bounce?** The next address format is tried (up to 3 people per company); a shared careers
   inbox is the fallback after two bounces.
3. **No reply after 5 days?** An automatic follow-up goes in the same thread, at most twice.
4. **Posting?** The daily 2:00 AM run applies to eligible Greenhouse, Ashby and Lever forms, lowest
   fit first.
5. **Anything comes back** is picked up by the inbox scan below and moves the card across the board.
   From here on it's all manual: the agent stops emailing that person and never replies for you.

**3. Inbox stages** (what each email is classified as): `applied` (receipt), `reply`,
`assessment`, `interview`, `offer`, `rejected`, `bounced`. The board shows the furthest a company
got, and a rejection ends it.

**4. Notifications.** New replies, assessments, interviews and offers are pushed to your phone
through ntfy, each linking to that company in the dashboard; a failed job pushes "Failed: <job>".

**5. What you still do:** reply to people who answer, schedule interviews, finish applications the
agent can't (Workday, CAPTCHA pages, forms needing a transcript), and send LinkedIn and X
messages, which are never automated.

The **Job pipeline** view reads both Gmail inboxes every 30 minutes and shows how the search is
converting:

- headline numbers: emailed, delivered, replies, applied, interviews, rejections;
- an outreach funnel (emailed → delivered → replied → interview) and an applications funnel
  (applied → confirmed by email → heard back → interview), with the drop-off at each step;
- takeaways computed from the numbers, not by AI. These cover how often guessed addresses bounce,
  reply rate by company stage, applications recorded as "not confirmed" that the employer did
  confirm by email, what needs you, who is done with follow-ups, and how fast replies come;
- three weeks day by day: what you sent, and what came back (confirmations, bounces, replies,
  rejections);
- replied / no reply / bounced by address type, by inbox and by company stage;
- a board of every company, one column per stage of its latest email: Waiting, Replied,
  Assessment, Interview, Offer, Rejected, Bounced. Click a card for the lead and its **Inbox**
  timeline.

It reads the inboxes read-only, looking back `PIPELINE_DAYS` (45). It downloads only new mail
from recruiting systems (Greenhouse, Lever, Ashby, Workday, CodeSignal, …), from people at
companies you emailed, bounce notices, and mail whose subject is about an application or
interview. Each email is classified with deterministic patterns and matched to its lead by
address, then domain, then company name. Only the sender, subject, stage and a 240-character
snippet are stored; never the full email. "Check inboxes now" scans on demand.

## Opportunity agent

### Sources

| Kind | Where it comes from |
|---|---|
| Hackathons | [Devpost](https://devpost.com/hackathons)'s JSON API (online, plus in-person nearby) and [MLH](https://www.mlh.com/seasons/2027/events)'s season page |
| Tech conferences | [confs.tech](https://confs.tech)'s data on GitHub (`CONFERENCE_TOPICS`), with talk-proposal deadlines |
| Research venues | [ccfddl](https://ccfddl.com) deadlines with CORE/CCF rank (`RESEARCH_AREAS`: AI, SE, HCI, DB, interdisciplinary) |
| Networking events | OpenAI web search of Luma, Eventbrite, Meetup, LinkedIn and X, TechTO, Communitech, DMZ and UW clubs near `EVENT_CITIES` (Mondays) |
| Anything else | `/find-opportunities` in Claude Code reads LinkedIn, X and Luma read-only and imports what it finds |

Structured feeds come first because they can't invent an event, and each is read on its own so
one changing format doesn't lose the rest. Only upcoming events that are online, in
`SEARCH_REGIONS` or in `EVENT_CITIES` are kept. A web-search event is kept only if it's dated in
the window and its own page loads and names it. Re-running never overwrites an event you marked.

### Is it worth going?

"Check details" (10 a day automatically, `DAILY_OPPORTUNITY_CHECKS`) reads the event's own pages
and records:

- where it is, and whether it's in person, online or hybrid;
- the apply-by date;
- whether they pay for travel: covered, partial, none or not stated, with what's paid, how to
  apply and the source page (a travel claim counts only if that page names the event);
- the cost to you, and the effort: light, moderate or heavy, with hours;
- eligibility, sponsors, prizes, and how work gets recognized;
- how your projects apply, with a fit score, and what makes it worth the trip.

Hackathons are checked first, online and nearby before far away, research venues last.

### Picked for you

After the checks, hackathons that clear this bar are marked Interested with the reason, so the
same morning run applies:

- **realistic:** nothing rules you out (a clear "no"; "unclear" is fine), still open, fit at
  least `AUTO_PICK_MIN_FIT` (70), and "heavy" only if online, where you choose the scope;
- **sponsored with recognition:** named sponsors or stated prizes, plus judging, awards, a
  showcase or interviews for winners;
- **reachable:** online from anywhere, in person in Canada or `EVENT_CITIES`, or anywhere that
  pays some or all of the travel.

It never touches anything you marked or skipped. Skip a pick to undo it;
`AUTO_PICK_HACKATHONS=false` turns it off.

### Applying for you

Hackathons and networking events marked **Interested** are applied to or RSVPed each morning,
and "Apply for me now" does one immediately. A browser agent works through the site one page at
a time: Devpost, an MLH event's own site, Luma, Eventbrite, Typeform or a Google Form. It fills
the form from `candidate_context.md`, the resume and the answer bank. Personal details are filled
in locally; the model only sees the question names. The result card shows what it did page by
page, with a screenshot when the event confirms it. See [Safety](#safety-and-privacy) for the
rules it can't break.

Devpost and MLH sign-in put a Cloudflare check in front of automated browsers, so those usually
come back "Needs you". Events with their own form, and Luma RSVPs, go through.

**Signing in** (once, on the laptop: it needs a screen):

```text
uv run internship-agent opportunities sign-in --server http://<your-server>:8765
```

A browser opens on Luma, Eventbrite, MLH and Devpost. For each, it types `GMAIL_ADDRESS`, reads
the code or link the site emails (read-only from Gmail), and creates the account if there isn't
one. It waits for you at any "verify you're human" box, and leaves anything it can't finish open
for you. Then those four sites' cookies only go to the server's application browser.

### Submission strategy

On a research venue or conference, "Plan a submission" reads the live call for papers. It lists
the tracks an undergraduate can realistically enter: student research competitions, posters,
late-breaking work, demos, non-archival workshops, undergraduate consortia and talk proposals.
Each comes with its deadline, format, eligibility and source page; a track whose page doesn't
name the venue is dropped. It then picks which of your projects to submit and what's missing,
lays out a dated plan back from the deadline, and lists ways to attend affordably. It never
invents results. Talk proposals and research submissions are never sent for you.

## Shared

### Calendar

One month grid for both agents, with a list of what's next:

- **Apply by:** from event checks and any posting deadline;
- **Deadlines:** submissions, papers, talk proposals;
- **Events:** event dates (weeks-long online ones only on their first day);
- **Follow-ups:** when each emailed person is due one.

By default it shows your follow-ups, events you marked, and checked events with fit 75+ or
travel paid. Click a kind in the legend to see all of it. **Download .ics** exports the same
items for Google, Apple or Outlook Calendar (`/api/calendar.ics`, `?everything=true` for all),
with IDs that stay stable across exports.

### Ask

**Ask ✦** is a chat that knows:

- your profile: `candidate_context.md`, the resume, your website (`WEBSITE_URL`,
  `WEBSITE_PAGES`), and every public GitHub repo (`GITHUB_USER`) with README excerpts. It's
  rebuilt at most daily;
- whatever lead or opportunity you have open;
- read-only tools to search stored opportunities and leads, read a repo's README, and search
  the web.

With a conference open, ask "what could I give a talk on here?" It picks your projects, drafts a
title and abstract, checks the call, and cites every claim ([GitHub: study-agent],
[website: experience], [resume]). It never invents experience. `CHAT_MODEL` sets the model
(default `gpt-6-luna`; `gpt-4o` works). The conversation stays in your browser.

### Outlook (optional)

Outlook mail and calendar are read through the
[Softeria Microsoft 365 MCP server](https://github.com/Softeria/ms-365-mcp-server) with
`--read-only --preset mail,calendar`, and the client calls only an allowlist of read tools.
`internship-agent inbox` groups recruiting emails by stage; `interviews --days 30` lists
interview-like events. `.mcp.json` registers the same server for Claude Code sessions here.

## Safety and privacy

- **Email is sent automatically once Gmail is connected** (`GMAIL_ADDRESS` + app password); the
  dashboard's own Send always needs a click. The five daily email batches run `guess-send --send` /
  `inbox-send --send` on their own (100 a day at most), the coffee-chat batch sends 10 a day, and
  follow-ups go out after 5 days of silence, at most twice, never after a reply or bounce, and only
  with `FOLLOWUPS_ENABLED=true`. You can still send one draft by hand from the dashboard (a second
  confirming click). Stop any of it with the commands in
  [Automatic emails and follow-ups](#automatic-emails-and-follow-ups).
- **Inbox tracking is read-only.** Gmail is read over IMAP with folders opened read-only, so nothing
  is marked read, moved or deleted. Outlook goes through a read-only MCP server.
- **Browser rules, in code:**
  - three checks before acting: the event's own site or a known platform, the page names the
    event, nothing asks for payment;
  - never a password, card or billing field, never a pay or checkout click, free tickets only;
  - stops at CAPTCHAs and bot checks, and never tries to get around them;
  - never ticks newsletter or marketing boxes;
  - "submitted" only when the page confirms it, and never retries anything unconfirmed on its
    own.
- **LinkedIn and X** are read only, never automated: no invitations, DMs, follows or posts.
- **Personal answers** come from the answer bank and are filled in locally; the AI sees question
  names, not your details. Logs never contain cookies, codes, form values or email bodies.
- **Every claim about you** in drafts, answers, strategies and chat comes from the resume,
  `candidate_context.md`, your website or GitHub, and is cited where shown.
- **The dashboard** answers only localhost and `DASHBOARD_ALLOWED_HOSTS` (the Tailscale
  address), and rejects cross-site requests.

## Commands

```text
# Internship agent
internship-agent leads find-startups --stage early --stage mid --count 8
internship-agent leads scrape-jobs | form-d | team-contacts | site-emails
internship-agent leads funding-news --days 30      # TechCrunch / PR Newswire / SiliconANGLE / HN
internship-agent leads big-tech-teams --company Google  # backend/data eng people at big tech, drafted (you send)
internship-agent leads contacts "<company>" | contacts-vcf data/contacts.vcf
internship-agent leads network [--limit 15]        # your 2nd/3rd degree LinkedIn connections per company
internship-agent leads import data/leads-inbox.json && leads score && leads draft-all
internship-agent leads guess-send --limit 20 [--area toronto|europe|new-york|sf|others] [--send]
internship-agent leads inbox-send --limit 20 [--area ...] [--send]
internship-agent leads application-campaign --target 20 --lowest-first
internship-agent leads apply <key> --dry-run
internship-agent leads followups [--send | --check-only]
internship-agent leads list | show <key> | mark <key> <status>

# Opportunity agent
internship-agent opportunities refresh [--events]
internship-agent opportunities check [<url>...]
internship-agent opportunities list [--kind research]
internship-agent opportunities strategy <url>
internship-agent opportunities apply [<url>...] [--dry-run]
internship-agent opportunities sign-in [--site luma ...] [--server <dashboard>]
internship-agent opportunities mark <url> interested

# Outlook (read-only)
internship-agent outlook login | status
internship-agent inbox
internship-agent interviews --days 30
```

Prefix each with `uv run`. In Claude Code, `/find-founders` and `/find-opportunities` gather
leads from X, LinkedIn and Luma read-only.

## Configuration

Settings come from `.env` (see `src/internship_agent/config.py` for all of them).

| Setting | Default | What it does |
|---|---|---|
| `OPENAI_API_KEY` | | Scoring, drafts, answers, checks, strategies, chat |
| `OPENAI_MODEL` · `OPENAI_WRITING_MODEL` · `CHAT_MODEL` | `gpt-6-luna` | Models for search and scoring, writing, and Ask |
| `DATABASE_URL` | | The shared `projects` Postgres database; files in `data/` without it |
| `RESUME_PATH` · `CANDIDATE_CONTEXT_PATH` | `data/resume.pdf` · `candidate_context.md` | What everything is grounded in |
| `GMAIL_ADDRESS` · `GMAIL_APP_PASSWORD` | | Main Gmail: sending, codes, inbox tracking |
| `OUTREACH_GMAIL_ADDRESS` · `OUTREACH_GMAIL_APP_PASSWORD` | | Second Gmail for new outreach |
| `FOLLOWUPS_ENABLED` · `FOLLOWUP_DAYS` | `false` · `5` | Automatic follow-ups |
| `LINKEDIN_CDP_URL` · `LINKEDIN_NETWORK_PER_RUN` · `LINKEDIN_NETWORK_PAUSE_SECONDS` | `DISCORD_CDP_URL` · `15` · `20` | The server browser signed in to LinkedIn, for `leads network` (read-only people search), and how gently it searches |
| `SEARCH_REGIONS` · `EVENT_CITIES` | Canada, USA, Europe · Toronto, Waterloo, Kitchener, Mississauga, Hamilton (change these) | Where to look and what counts as nearby |
| `RESEARCH_AREAS` · `CONFERENCE_TOPICS` | AI, SE, HI, DB, MX · general, python, … | Research and conference feeds |
| `DAILY_OPPORTUNITY_CHECKS` | `10` | Event checks per morning |
| `AUTO_PICK_HACKATHONS` · `AUTO_PICK_MIN_FIT` | `true` · `70` | Picked for you |
| `PIPELINE_SYNC_MINUTES` · `PIPELINE_DAYS` | `30` · `45` | Job pipeline inbox scans |
| `GITHUB_USER` · `WEBSITE_URL` | empty · empty | Ask's profile |
| `XAI_API_KEY` | | Grok's X search for funding posts |
| `NTFY_TOPIC` · `DASHBOARD_URL` | | Phone pushes and the link they open |
| `DASHBOARD_ALLOWED_HOSTS` | | Extra hosts the dashboard answers (the Tailscale IP) |
| `OUTLOOK_ORG_MODE` | `false` | `true` for a university mailbox |

## Storage

Each kind of record is an `intern_agent_<name>` table, `(id, key, data jsonb)`, in the shared
`projects` Postgres database:

| Table | Holds |
|---|---|
| `leads` | Every startup, founder and posting, with fit, drafts, people and application state |
| `opportunities` | Every event and venue, with checks, strategies and application results |
| `pipeline` | One event per tracked email (sender, subject, stage, snippet) |
| `preferences` · `answer_bank` | Learned rules · saved personal answers |
| `sent_log` · `openai_usage` · `xai_usage` | What was sent · token counts (no prompts) |

Without `DATABASE_URL` the same records are files in `data/`, which is git-ignored.

## Development

```text
uv run pytest
uv run ruff check .
uv run mypy src
```

AI and browser output is validated with Pydantic at the boundary. Deterministic logic is
tested directly, and browser flows against fake pages.
