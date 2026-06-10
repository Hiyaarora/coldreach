# coldreach

**A command-line tool that writes and sends personalized job-application emails to recruiters — one tailored email per company, reviewed by you before it goes out.**

Reaching out to recruiters one by one is slow, and generic mass emails get ignored. coldreach reads a spreadsheet of recruiter contacts, drafts a genuinely personalized email for each company using an LLM, and lets you review every message before sending it from your own Gmail — with your resume attached automatically.

---

## Features

- **Personalized per company** — an LLM writes a unique opening line for each company; the rest of your pitch stays consistent and professional.
- **You stay in control** — every email is shown in full with a quality checklist; you approve, edit, or skip each one. Nothing is ever sent automatically.
- **Interactive menu** — pick an action with the arrow keys; no flags to memorize.
- **Resume attached** — your PDF is attached to every email, and you can swap it anytime.
- **No duplicates** — a sent-log records every email so the same recruiter is never contacted twice.
- **Sends from your Gmail** — uses secure Google OAuth; your credentials stay on your machine.

---

## How it works

1. You provide a recruiter spreadsheet (`.xlsx` with **Company · Recruiter Name · Email**) and your resume PDF.
2. coldreach reads the contacts, skipping blank, duplicate, and invalid rows.
3. For each recruiter not yet contacted, it generates a company-specific opening line and assembles the full email.
4. You review the draft alongside a pre-send checklist, then **approve / edit / skip**.
5. On approval, the email is sent through Gmail with your resume attached and recorded in the log.

---

## Tech Stack

| Purpose | Technology |
|---|---|
| Language | Python 3.11+ |
| Email generation | Groq (`llama-3.3-70b-versatile`) |
| Email delivery | Gmail API (Google OAuth) |
| Spreadsheet parsing | openpyxl |
| Interactive prompts | questionary |
| Testing | pytest |

---

## Setup

**Prerequisites:** Python 3.11+, a Google account, a recruiter spreadsheet (`.xlsx` with **Company · Recruiter Name · Email** columns), and your resume as a PDF.

**1. Get the code and install dependencies**

```bash
git clone https://github.com/Hiyaarora/coldreach.git
cd coldreach
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

**2. Add your Groq API key**

Create a free key at [console.groq.com](https://console.groq.com) and add it to `.env` as `GROQ_API_KEY`.

**3. Set up Google credentials**

In the [Google Cloud Console](https://console.cloud.google.com), enable the **Gmail API**, create **Desktop app** OAuth credentials, and save the downloaded file as `client_secret.json` in the project folder. On the consent screen, choose **External** and add your own email as a test user.

---

## Usage

Sign in to Google once, then launch the interactive menu:

```bash
python main.py login     # one-time Google sign-in
python main.py           # interactive menu
```

The menu asks for your **resume** and **spreadsheet** paths, then offers:

| Option | What it does |
|---|---|
| **Send all** | Previews every email, then sends them all after a single confirmation |
| **One company** | Drafts and sends for a single company by name |
| **Some emails** | Sends a chosen number, then asks how many to do next |
| **Status** | Shows how many emails have been sent and skipped |

For each draft you choose **approve / edit / skip** (editing opens your `$EDITOR`). Press **Ctrl+C** at any time to exit cleanly.

Prefer flags? You can skip the menu:

```bash
python main.py draft --sheet hr.xlsx --resume resume.pdf [--send-all | --company "Acme" | --max 5]
```

---

## Safety & Reliability

- **Human approval on every send** — no email leaves without your confirmation.
- **No duplicate outreach** — the sent-log (`~/.coldreach/outreach_log.csv`) prevents re-emailing.
- **Quality checks** — each draft is flagged for clichés, excessive length, or a missing subject or resume reference before you send.
- **Private by default** — your API key, OAuth token, and Google credentials stay on your machine and are excluded from version control.

---

## Tests

```bash
python -m pytest -q
```

Groq and Gmail are mocked, so the suite runs with **no network calls and no emails sent**.
