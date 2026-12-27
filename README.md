<div align="center">

<img src="docs/logo.svg" width="76" alt="">

# Intern Agent

**Finds internships worth your time and writes to the people behind them.**

Pick your engineering field and term. It finds funded startups and open roles, scores them against<br>your resume, drafts and sends outreach, follows up, applies and tracks every reply. It also finds hackathons and events worth going to.

![Python 3.12](https://img.shields.io/badge/python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=flat-square&logo=fastapi&logoColor=white)
![OpenAI](https://img.shields.io/badge/OpenAI-web_search_+_structured_output-412991?style=flat-square)
![Postgres](https://img.shields.io/badge/Postgres-optional-336791?style=flat-square&logo=postgresql&logoColor=white)
![Sends email automatically](https://img.shields.io/badge/outreach_%2B_follow--ups-sent_automatically-b3261e?style=flat-square)
![Inbox tracking: read-only](https://img.shields.io/badge/inbox_tracking-read--only-0078D4?style=flat-square)
![Local-first](https://img.shields.io/badge/local--first-1f4d35?style=flat-square)

[What it does](#what-it-does) · [Read this first](#read-this-first) · [Set it up](#set-it-up) · [Use it](#use-it) · [Gmail](#connect-gmail-and-send-automatically) · [How it works](#how-it-works) · [Full guide](#more)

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
- It starts set to software, Winter 2027 (January to April). Change that in the dashboard under [What I'm looking for](#1-say-what-youre-looking-for).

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

### 1. Say what you're looking for

Press **What I'm looking for** at the top of the dashboard:

- **Fields**, in any mix: software, data science and AI, computer and embedded, hardware, electrical, mechatronics and robotics, mechanical, aerospace, automotive, systems design, civil, architectural, environmental, chemical, materials, nanotechnology, biomedical, industrial, manufacturing, mining and geological, petroleum, nuclear, agricultural.
- **Term, months and role**, for example `Summer 2027`, `May-August`, `data science`.
- **Anything else** in your own words: industries, tech, company size, places, what to avoid.

Also put your real skills and pitch in `profile.toml` and your resume. Scores and emails are based on them.

> **Not every field is equally covered.** The public internship lists are about software, data and hardware. Other fields rely on company job boards, startup searches and SEC filings, so expect far fewer open roles. If you change the term or months, the filter that drops postings for the wrong term is switched off.

### 2. Find leads

| Button or command | What it searches |
| --- | --- |
| **Find new leads** | The last 14 days of funding news and 7 days of SEC Form D filings (new US raises, in the industries matching your fields). Needs `GMAIL_ADDRESS` in `.env`, which the SEC is given as the contact it requires. Can take several minutes. |
| Startup and big-company search, in the dashboard | Web search for startups that recently raised, and open postings. |
| `uv run internship-agent leads find-startups --stage early --stage mid --count 8` | The startup search, from a terminal. |
| `uv run internship-agent leads scrape-jobs` | Internship lists and job boards. |

Each new lead is scored with your OpenAI key. Finding leads never sends email.

### 3. Review

Open a lead to see its fit, people, draft and application answers. Edit anything. Add a note to teach it what to skip.

### 4. Send

- **One at a time:** **Send email** asks you to confirm with a second click.
- **A batch:** **✉ Send startup emails** filters startups by stage, region, fit score and whether the address is published, lets you untick anyone, then shows each email before you confirm (up to 20 at a time). No timers needed. Do not use it while a scheduled batch is due.
- **On a schedule:** see the next section.

Both need Gmail connected. Some addresses are **guessed** (such as `first@company.com`) and may bounce; tick **Published addresses only** to skip them.

## Connect Gmail and send automatically

The agent sends through your own Gmail using an **app password**: a 16-character password that Google issues for one app. Your normal password is never used, and you can revoke it at any time.

**1. Create the app password.** Turn on [2-Step Verification](https://myaccount.google.com/signinoptions/two-step-verification), then open [App passwords](https://myaccount.google.com/apppasswords), name it `intern-agent` and copy the code. Work and school accounts may not allow this.

**2. Add it to `.env`** and restart:

```sh
GMAIL_ADDRESS=you@gmail.com
GMAIL_APP_PASSWORD=abcdefghijklmnop
# optional second account for cold outreach, so bounces stay out of your main inbox
OUTREACH_GMAIL_ADDRESS=
OUTREACH_GMAIL_APP_PASSWORD=
# add this line only if you want automatic follow-ups
FOLLOWUPS_ENABLED=true
```

```sh
docker compose up -d
```

Now **Send email** works in the dashboard, one email at a time.

**3. Preview a batch.** Without `--send` it only lists who would be emailed:

```sh
docker compose exec dashboard /app/.venv/bin/internship-agent leads guess-send --limit 20
```

**4. Turn on automatic sending.** On a Linux server, with the folder at `~/projects/intern-agent` (clone with `git clone https://github.com/aaravhmodi/agent-intern ~/projects/intern-agent`):

```sh
mkdir -p ~/.config/systemd/user && cp systemd/*.service systemd/*.timer ~/.config/systemd/user/
systemctl --user daemon-reload
loginctl enable-linger "$USER"      # keeps timers running after you log out
systemctl --user enable --now internship-inbox-check.timer      # records replies and bounces
systemctl --user enable --now internship-email-batch-toronto.timer
systemctl --user enable --now internship-followups.timer
```

Enable only the batches you want: `europe`, `toronto`, `new-york`, `sf` or `others`. The times are Toronto time; edit the `.timer` files to change them.

### What it then does

| | What happens |
| --- | --- |
| **First email** | Each batch sends up to 20 emails to leads never emailed before; all five together send up to 100 a day. Addresses without a published email are **guessed** from name formats, so some will bounce and be retried. |
| **Who is skipped** | Anyone already emailed by a batch, and any company where someone replied. |
| **Follow-ups** | After 5 days with no reply, in the same thread, at most twice, with fixed wording. Never after a reply or bounce. |
| **Replies** | Recorded in the job pipeline. The agent never answers: from the first reply on, it is up to you. |

**To stop**, run `systemctl --user disable --now <name>.timer` for each timer you enabled, and remove `FOLLOWUPS_ENABLED=true`. Gmail limits how much you can send, and cold email in bulk can get an account restricted, so start with one batch.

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

<!-- architecture-diagram -->
### Architecture diagram

```mermaid
flowchart TD

subgraph group_entry_points["Entry points"]
  node_dashboard_app["Dashboard app<br/>[app.py]"]
  node_leads_cli["Leads CLI<br/>[cli.py]"]
  node_main_cli["Main CLI<br/>[cli.py]"]
  node_user(("User"))
end

subgraph group_discovery_and_scoring["Discovery and scoring"]
  node_opportunity_sources["Opportunity sources"]
  node_x_search["X search<br/>[x_search.py]"]
  node_web_search["Web search<br/>[search.py]"]
  node_ai_scoring["AI scoring<br/>[ai.py]"]
  node_opportunity_run["Opportunity run<br/>[run.py]"]
end

subgraph group_outreach["Outreach"]
  node_pipeline["Pipeline<br/>[pipeline.py]"]
  node_mailer["Mailer<br/>[mailer.py]"]
  node_mailbox["Mailbox<br/>[mailbox.py]"]
  node_follow_up_run["Follow-up run<br/>[followup_run.py]"]
  node_notifications["Notifications<br/>[notify.py]"]
end

subgraph group_applications["Applications"]
  node_workflow_engine["Workflow engine<br/>[workflows.py]"]
  node_application_browser["Application browser<br/>[browser.py]"]
  node_opportunity_browser["Opportunity browser<br/>[browser.py]"]
  node_apply_runner["Apply runner<br/>[apply.py]"]
end

subgraph group_state_and_services["State and services"]
  node_lead_store[("Lead store<br/>[store.py]")]
  node_database["Database<br/>[db.py]"]
  node_configuration["Configuration<br/>[config.py]"]
  node_outlook_client["Outlook client<br/>[client.py]"]
  node_gmail{{"Gmail"}}
end

node_user -->|"opens dashboard"| node_dashboard_app
node_user -->|"runs CLI"| node_main_cli
node_dashboard_app -->|"starts scan"| node_opportunity_run
node_dashboard_app -->|"scans"| node_pipeline
node_opportunity_run -->|"collects roles"| node_opportunity_sources
node_opportunity_run -.->|"searches X"| node_x_search
node_opportunity_run -.->|"searches web"| node_web_search
node_opportunity_sources -->|"scores opportunities"| node_ai_scoring
node_pipeline -.->|"sends outreach"| node_mailer
node_pipeline -->|"reads mailbox"| node_mailbox
node_follow_up_run -->|"checks replies"| node_mailbox
node_follow_up_run -.->|"sends notifications"| node_notifications
node_workflow_engine -->|"drives browser"| node_application_browser
node_workflow_engine -.->|"runs applications"| node_apply_runner
node_dashboard_app -->|"prepares application"| node_workflow_engine
node_leads_cli -->|"prepares application"| node_workflow_engine
node_leads_cli -->|"runs follow-ups"| node_follow_up_run
node_lead_store -->|"persists leads"| node_database
node_outlook_client -->|"authenticates login"| node_configuration
node_mailbox -->|"reads mail"| node_gmail
node_workflow_engine -->|"opens lead store"| node_lead_store
node_opportunity_run -->|"uses"| node_opportunity_browser

click node_dashboard_app "https://github.com/aaravhmodi/agent-intern/blob/main/src/internship_agent/dashboard/app.py"
click node_leads_cli "https://github.com/aaravhmodi/agent-intern/blob/main/src/internship_agent/leads/cli.py"
click node_main_cli "https://github.com/aaravhmodi/agent-intern/blob/main/src/internship_agent/cli.py"
click node_opportunity_sources "https://github.com/aaravhmodi/agent-intern/tree/main/src/internship_agent/sources"
click node_x_search "https://github.com/aaravhmodi/agent-intern/blob/main/src/internship_agent/x_search.py"
click node_web_search "https://github.com/aaravhmodi/agent-intern/blob/main/src/internship_agent/search.py"
click node_ai_scoring "https://github.com/aaravhmodi/agent-intern/blob/main/src/internship_agent/ai.py"
click node_opportunity_run "https://github.com/aaravhmodi/agent-intern/blob/main/src/internship_agent/opportunities/run.py"
click node_pipeline "https://github.com/aaravhmodi/agent-intern/blob/main/src/internship_agent/pipeline.py"
click node_mailer "https://github.com/aaravhmodi/agent-intern/blob/main/src/internship_agent/mailer.py"
click node_mailbox "https://github.com/aaravhmodi/agent-intern/blob/main/src/internship_agent/mailbox.py"
click node_follow_up_run "https://github.com/aaravhmodi/agent-intern/blob/main/src/internship_agent/followup_run.py"
click node_notifications "https://github.com/aaravhmodi/agent-intern/blob/main/src/internship_agent/notify.py"
click node_workflow_engine "https://github.com/aaravhmodi/agent-intern/blob/main/src/internship_agent/workflows.py"
click node_application_browser "https://github.com/aaravhmodi/agent-intern/blob/main/src/internship_agent/applications/browser.py"
click node_opportunity_browser "https://github.com/aaravhmodi/agent-intern/blob/main/src/internship_agent/opportunities/browser.py"
click node_apply_runner "https://github.com/aaravhmodi/agent-intern/blob/main/src/internship_agent/opportunities/apply.py"
click node_lead_store "https://github.com/aaravhmodi/agent-intern/blob/main/src/internship_agent/leads/store.py"
click node_database "https://github.com/aaravhmodi/agent-intern/blob/main/src/internship_agent/db.py"
click node_configuration "https://github.com/aaravhmodi/agent-intern/blob/main/src/internship_agent/config.py"
click node_outlook_client "https://github.com/aaravhmodi/agent-intern/blob/main/src/internship_agent/outlook/client.py"

classDef toneNeutral fill:#f8fafc,stroke:#334155,stroke-width:1.5px,color:#0f172a
classDef toneBlue fill:#dbeafe,stroke:#2563eb,stroke-width:1.5px,color:#172554
classDef toneAmber fill:#fef3c7,stroke:#d97706,stroke-width:1.5px,color:#78350f
classDef toneMint fill:#dcfce7,stroke:#16a34a,stroke-width:1.5px,color:#14532d
classDef toneRose fill:#ffe4e6,stroke:#e11d48,stroke-width:1.5px,color:#881337
classDef toneIndigo fill:#e0e7ff,stroke:#4f46e5,stroke-width:1.5px,color:#312e81
classDef toneTeal fill:#ccfbf1,stroke:#0f766e,stroke-width:1.5px,color:#134e4a
class node_dashboard_app,node_leads_cli,node_main_cli,node_user toneBlue
class node_opportunity_sources,node_x_search,node_web_search,node_ai_scoring,node_opportunity_run toneAmber
class node_pipeline,node_mailer,node_mailbox,node_follow_up_run,node_notifications toneMint
class node_workflow_engine,node_application_browser,node_opportunity_browser,node_apply_runner toneRose
class node_lead_store,node_database,node_configuration,node_outlook_client,node_gmail toneIndigo
```

## More

The [full guide](docs/GUIDE.md) covers every [dashboard view](docs/GUIDE.md#the-dashboard), [commands](docs/GUIDE.md#commands), [settings](docs/GUIDE.md#configuration), the [daily schedule](docs/GUIDE.md#every-day-on-the-server), storage and development.
