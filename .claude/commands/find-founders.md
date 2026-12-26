---
description: Find founders on X who recently raised, save them as leads, and score their fit
argument-hint: "[how many leads, default 10] [focus, e.g. 'AI infra' or 'your city']"
---

Find founders of startups that announced a funding round in the last 60 days and who might
take a Winter 2027 (Jan–Apr) software-engineering intern. Arguments: $ARGUMENTS

## Rules
- **Read-only.** Never post, like, reply, follow, DM, or change anything on X or any other site.
  Outreach is drafted locally and sent by the user.
- Use Claude in Chrome (load the `anthropic-skills:chrome-browser` skill first) and open a new tab.
  Browse at a human pace. Stop and ask if X shows a login wall, a rate limit, or a captcha.
- Every lead needs a `source_url` for the raise: the founder's announcement post on X, a
  press release, or a news article. Do not guess rounds, amounts, dates, or handles. Leave a
  field empty if you could not confirm it.
- Startups are the priority. Search Canada, the USA and Europe: pre-seed, seed and Series A/B,
  software-heavy teams. Note that US/European roles may need a visa for a Canadian student.

## Where to look
1. X search (Latest tab), e.g. `"we raised" seed`, `"excited to announce" "pre-seed"`,
   `"Series A" "we're hiring" engineers`, limited to the last 60 days.
2. Funding news: BetaKit and The Logic (Canada); TechCrunch, Axios Pro Rata, Crunchbase News and
   YC launches (USA); Sifted, EU-Startups and Tech.eu (Europe); plus company blogs. From each article,
   find the founder's X profile.
3. On each founder's profile and company site, note what they build, location, and hiring
   signals (careers page, "we're hiring" posts, intern mentions).

## Output
Write a JSON list to `data/leads-inbox.json` with objects of this shape (see
`src/internship_agent/leads/schemas.py`):

```json
{
  "kind": "founder",
  "contact_name": "Jane Doe",
  "company": "Acme AI",
  "contact_role": "Co-founder & CTO",
  "x_handle": "janedoe",
  "linkedin_url": "https://www.linkedin.com/in/janedoe",
  "email": "jane@acme.ai",
  "email_status": "pattern",
  "email_source": "",
  "people": [
    {"name": "Sam Lee", "role": "Founding Engineer", "linkedin_url": "https://www.linkedin.com/in/samlee", "source_url": "https://acme.ai/team"}
  ],
  "company_url": "https://acme.ai",
  "round": "seed",
  "amount_usd": 4000000,
  "announced_on": "2026-09-20",
  "source_url": "https://x.com/janedoe/status/...",
  "what_they_build": "One or two factual sentences.",
  "location": "your city, ON",
  "hiring_signals": ["Careers page lists a founding engineer role"]
}
```

`round` is one of `pre-seed`, `seed`, `series-a`, `series-b`, `other`.

Emails: use `email_status: "published"` (with the page in `email_source`) only for an address
you actually saw on a public page. Otherwise, if the company's address format is publicly
evident (another published address at the same domain), build a guess with
`internship_agent.leads.emails.guess_email` and set `email_status: "pattern"`. Leave `email`
empty if neither applies. Never present a guess as verified.

`people`: at least three other people at the company to connect with on LinkedIn, each with
the page that shows they work there in `source_url`. At a pre-seed or seed startup, the other
founders and first engineers. At Series A and later a co-founder is the wrong person to ask
about an internship: list an engineering manager or head of engineering, a recruiter, and
engineers on the team (alumni of your school first). Never invent a person or a profile
URL; list fewer than three if that is all you can source.

LinkedIn: light and read-only. Open at most a few profiles per company, only to confirm a
name and title, and stop immediately on any warning, login wall or captcha.

Then run:

```
uv run internship-agent leads import data/leads-inbox.json
uv run internship-agent leads score
uv run internship-agent leads draft-all
uv run internship-agent leads export
```

Finish with the top leads, their fit verdicts and main concerns, and offer to run
`leads draft <key>` for the strongest ones.
