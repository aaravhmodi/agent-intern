import sys
from pathlib import Path

from pydantic import SecretStr
from pydantic_settings import BaseSettings, SettingsConfigDict

DEFAULT_NPX = "npx.cmd" if sys.platform == "win32" else "npx"


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    outlook_mcp_command: str = DEFAULT_NPX
    outlook_mcp_package: str = "@softeria/ms-365-mcp-server@0.158.0"
    # Set true for Microsoft 365 work/school accounts (for example a university mailbox).
    outlook_org_mode: bool = False
    timezone: str = "America/Toronto"

    openai_api_key: str | None = None
    openai_model: str = "gpt-6-luna"
    openai_writing_model: str = "gpt-6-luna"
    # The dashboard's Ask chat: its model (e.g. gpt-4o), and where your profile comes from
    # (plus candidate_context_path and the resume).
    chat_model: str = "gpt-6-luna"
    github_user: str = ""
    website_url: str = ""
    website_pages: list[str] = ["", "/experience", "/projects", "/articles"]
    resume_path: Path = Path("data/resume.pdf")
    candidate_context_path: Path = Path("candidate_context.md")
    data_dir: Path = Path("data")
    # Postgres for leads (set on the server); without it they live in data/leads.json.
    database_url: str | None = None
    # Open (not applied/skipped) postings the dashboard keeps topped up.
    target_open_postings: int = 15
    # Grok is used only for searching X posts (x_search), kept cheap and capped.
    xai_api_key: str | None = None
    xai_model: str = "grok-4.20-0309-non-reasoning"
    xai_max_calls_per_run: int = 3

    # The server's signed-in Discord browser (compose.yaml sets it); unset = no Discord scrape.
    discord_cdp_url: str | None = None
    # The same browser, signed in to LinkedIn, for finding your 2nd and 3rd degree connections
    # at each company. Unset = use discord_cdp_url. Companies checked per `leads network` run,
    # and the seconds waited between searches so LinkedIn does not see a script hammering it.
    linkedin_cdp_url: str | None = None
    linkedin_network_per_run: int = 15
    linkedin_network_pause_seconds: float = 20.0

    # Where to look for startups and postings: canada, usa, europe.
    search_regions: list[str] = ["canada", "usa", "europe"]
    # Extra public job feeds `leads scrape-jobs` reads besides Simplify and startup boards.
    hn_hiring_jobs: bool = True  # Hacker News "Who is hiring?" thread
    speedrun_jobs: bool = True  # a16z speedrun / portfolio talent network

    # Opportunity agent. In-person events count as nearby when in search_regions or one of
    # these cities (Devpost locations are often just a city); event search looks here.
    event_cities: list[str] = ["Toronto", "Waterloo", "Kitchener", "Mississauga", "Hamilton"]
    # ccfddl research areas: AI, SE, HI (HCI), DB, MX (interdisciplinary), NW, SC, DS, CT, CG.
    research_areas: list[str] = ["AI", "SE", "HI", "DB", "MX"]
    # Events the daily refresh checks with AI (location, travel paid, effort, fit), one web
    # search each; others are checked from the dashboard.
    daily_opportunity_checks: int = 10
    # Job pipeline: the dashboard reads both Gmail inboxes (read-only) this often for replies,
    # assessments, interviews, offers and rejections, looking back this many days. 0 = off.
    pipeline_sync_minutes: int = 30
    pipeline_days: int = 45
    # After the checks, mark hackathons Interested for you (so the morning run applies) when
    # they're realistic (eligible, not heavy, fit >= this) and sponsored with recognition
    # (sponsors or prizes, and judging/awards/showcase): online from anywhere, in person if
    # nearby or travel is paid. Never touches anything you marked or skipped.
    auto_pick_hackathons: bool = True
    auto_pick_min_fit: int = 70
    # confs.tech topic files (github.com/tech-conferences/conference-data).
    conference_topics: list[str] = [
        "general",
        "python",
        "javascript",
        "typescript",
        "data",
        "devops",
        "opensource",
        "api",
    ]

    # Gmail sending (dashboard "Send" button). Use a Google app password, never your
    # account password: https://myaccount.google.com/apppasswords
    gmail_address: str | None = None
    gmail_app_password: SecretStr | None = None
    # A second Gmail that all new outreach goes out from, so bounces from guessed
    # addresses never hurt the main account (applications, real conversations).
    outreach_gmail_address: str | None = None
    outreach_gmail_app_password: SecretStr | None = None

    # Automatic follow-ups (`leads followups`): off unless switched on. One goes out
    # after this many days without a reply, to at most this many people in one run.
    followups_enabled: bool = False
    followup_days: int = 5
    followup_daily_limit: int = 25

    # Daily run (`leads daily`): ntfy topic your phone subscribes to (https://ntfy.sh).
    # No topic means no push. The legacy daily count controls remain accepted for old .envs;
    # the current prep run covers every open posting in the database.
    daily_new_postings: int = 10
    daily_prepare: int = 6
    daily_min_score: int = 60
    ntfy_server: str = "https://ntfy.sh"
    ntfy_topic: str | None = None
    dashboard_url: str | None = None

    # Browser-driven applications. Sign in once with `internship-agent leads browser-login`.
    auto_submit_applications: bool = True
    application_browser_dir: Path = Path("data/application-browser")

    # Extra hostnames the dashboard answers to, e.g. a Tailscale IP when run on another machine.
    dashboard_allowed_hosts: list[str] = []

    @property
    def gmail_ready(self) -> bool:
        password = self.gmail_app_password.get_secret_value() if self.gmail_app_password else ""
        return bool(self.gmail_address and password.strip())

    @property
    def outreach_ready(self) -> bool:
        password = (
            self.outreach_gmail_app_password.get_secret_value()
            if self.outreach_gmail_app_password
            else ""
        )
        return bool(self.outreach_gmail_address and password.strip())

    def gmail_account(self, sent_from: str | None) -> tuple[str, str]:
        """(address, app password) of the Gmail an email to a lead goes out from.

        sent_from is the account a lead was first emailed from; "outreach" asks for the
        outreach account. Anything else, or no outreach account set up, is the main one.
        """
        outreach = (self.outreach_gmail_address or "").lower()
        if self.outreach_ready and sent_from in ("outreach", outreach):
            assert self.outreach_gmail_address and self.outreach_gmail_app_password
            return self.outreach_gmail_address, self.outreach_gmail_app_password.get_secret_value()
        if not self.gmail_address or not self.gmail_app_password:
            raise ValueError("Set GMAIL_ADDRESS and GMAIL_APP_PASSWORD in .env to send email.")
        return self.gmail_address, self.gmail_app_password.get_secret_value()

    def outlook_server_args(self, *extra: str) -> list[str]:
        args = ["-y", self.outlook_mcp_package, "--read-only", "--preset", "mail,calendar"]
        if self.outlook_org_mode:
            args.append("--org-mode")
        return [*args, *extra]


def get_settings() -> Settings:
    return Settings()
