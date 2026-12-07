# ScrapingEmailingApp

A full-stack lead generation, validation, scoring, and automated email outreach web application built with **React** and **Flask**.

## Overview

ScrapingEmailingApp streamlines B2B/professional prospecting from end to end:

1. **Authentication** — Secure user registration and login with email/password (`bcrypt` + JWT) as well as Google OAuth 2.0 (`@react-oauth/google` & `google-auth`).
2. **Targeted Query Generation & Web Scraping** — Builds targeted Google search queries (`site:<domain> "<email_domain>" "<sector>"`) and scrapes search results with **Selenium** and **BeautifulSoup**, exporting raw leads to CSV (`scrapped_data.csv`).
3. **Email Verification & Deduplication** — Extracts email addresses, removes duplicates, and checks deliverability via **DNS MX** record lookups (`dnspython`) and **SMTP** verification (`cleaned_data.csv`).
4. **Contact Segmentation** — Enriches lead records by extracting names from email addresses and country codes from email domains or LinkedIn subdomains (`segmented_data.csv`).
5. **Lead Scoring** — Scores each contact based on profile completeness (name, sector, location) with a priority bonus for European locations (`scored_data.csv`), available for CSV download or reset.
6. **Localized Email Campaigns** — Generates score-tiered outreach emails, translates them automatically into the contact's regional language using `deep-translator` (Google Translator), and dispatches them via **Gmail SMTP** (`smtp.gmail.com:587`) with configurable company details and unsubscribe links.

## Tech Stack

- **Frontend:** React 18, React Router, Axios, `@react-oauth/google`
- **Backend:** Python, Flask, Flask-CORS, MySQL (`mysql-connector-python`), PyJWT / `python-jwt`, `bcrypt`, `google-auth`
- **Scraping & Data Pipeline:** Selenium, BeautifulSoup4, `retrying`, `dnspython`, `pandas`, `numpy`, `deep-translator`

## Project Structure

```text
ScrapingEmailingApp/
├── backend/
│   ├── app.py                 # Flask API endpoints (/api/register, /api/login, /api/google-login, /api/scrape, /api/process, /api/download, /api/reset, /api/email)
│   ├── config.py              # Environment, MySQL, and Google OAuth configuration
│   ├── models.py              # MySQL database helper (users table)
│   ├── requirements.txt       # Python dependencies
│   ├── data/                  # Generated pipeline CSVs and ChromeDriver logs
│   └── utils/
│       ├── scraper.py         # Selenium + BeautifulSoup Google scraper
│       ├── email_checker.py   # Email extraction, deduplication, MX & SMTP validation
│       ├── segmenter.py       # Name & location extraction
│       ├── scorer.py          # Lead scoring logic
│       └── emailer.py         # Multi-language translation & Gmail SMTP sender
└── frontend/
    ├── package.json
    └── src/
        ├── App.js
        ├── components/
        │   ├── Login.js       # Email/password & Google OAuth login/signup UI
        │   └── Scraper.js     # Query builder, pipeline controls & campaign form
        └── services/
            └── api.js
```

## Getting Started

### Prerequisites

- Python 3.x & `pip`
- Node.js & `npm`
- MySQL server (database `scraping_app` with a `users` table)
- Google Chrome & matching `chromedriver`

### Backend Setup

```bash
cd backend
pip install -r requirements.txt
# Configure .env with SECRET_KEY and GOOGLE_CLIENT_ID, and update MySQL settings in config.py if needed
python app.py
```

### Frontend Setup

```bash
cd frontend
npm install
# Configure .env if required for Google OAuth Client ID
npm start
```

The frontend runs on `http://localhost:3000` and communicates with the Flask API on `http://localhost:5000`.