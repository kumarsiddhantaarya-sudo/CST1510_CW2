<div align="center">

# Repo Tracker App

**A web app for exploring and managing GitHub repository data, with a login and an AI assistant.**

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/built%20with-Streamlit-ff4b4b.svg)](https://streamlit.io/)

[Live App](https://cst1510cw2-afxbq5snedaycthnzfqv2n.streamlit.app/) · [Demo Video](https://paste-your-video-link-here)


</div>

---

## About

Repo Tracker App lets a registered user explore, analyse and manage data about the GitHub repositories of the Python organisation. It is aimed at anyone who wants a quick picture of which open-source projects are popular, active or large. The data comes from the public GitHub API (https://api.github.com/orgs/python/repos) and covers 99 repositories.

## Features

- **Secure login** – registration and sign-in with bcrypt-hashed passwords, and a 3-minute lockout after 3 wrong passwords
- **SQLite database** – full CRUD using parameterised queries
- **Data page** – search, filter and sort the repositories
- **Dashboard** – metrics and charts, grouped by any text column and measured by any number column
- **AI chat page** – ask questions about the data using Groq (through the `openai` library)
- **External data** – fetched from the GitHub API and loaded into the database automatically

## Tech Stack

| Area | Tools |
|---|---|
| Language | Python 3.11+ |
| Web app | Streamlit |
| Database | SQLite |
| Security | bcrypt, Streamlit secrets |
| Data | pandas, requests |
| AI | Groq API (via the openai library) |

## Getting Started

**Prerequisites:** Python 3.11+ and Git.

```bash
git clone https://github.com/kumarsiddhantaarya-sudo/CST1510_CW2.git
cd CST1510_CW2
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python fetch_data.py               # download the data
python load_data.py                # load it into the database (the app also does this itself if the database is empty)
streamlit run main.py
```

### Configuration

The AI page needs an API key. Get a free key at console.groq.com, copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`, and put your key in it. **Never commit `secrets.toml`.**

```toml
AI_API_KEY = "your-key-here"
```

Without a key, the AI page shows setup instructions and the rest of the app still works.

## Usage

1. **Register** a new account and **log in**.
2. Open the **Data** page to search, filter and sort the repositories.
3. Open the **Dashboard** to see metrics and charts.
4. Open the **Manage** page to add, edit or delete records.
5. Open the **Ask AI** page to ask questions about the data.


## Project Structure

```text
CST1510_CW2/
├── main.py              # Streamlit entry point (login / home)
├── pages/
│   ├── 1_Data.py        # Search, filter and sort the data
│   ├── 2_Dashboard.py   # Metrics and charts
│   ├── 3_manage.py      # Add, edit and delete rows
│   └── 4_Ask_AI.py      # AI chat assistant
├── app_model/
│   ├── db.py            # Database connection
│   ├── schema.py        # Table definitions
│   ├── users.py         # Registration, login and lockout
│   ├── records.py       # CRUD functions for records
│   ├── session.py       # Remembers who is logged in
│   └── ai.py            # Asks the AI about the data
├── DATA/                # raw.csv (app.db is created locally and not committed)
├── fetch_data.py        # Downloads data from the GitHub API
├── load_data.py         # Loads the CSV into SQLite
├── .streamlit/
│   ├── secrets.toml         # API key (not committed)
│   └── secrets.toml.example # Template for the key file
├── requirements.txt
├── .gitignore
└── README.md
```

## Testing

There are no automated tests. I checked the app by hand with a new account:

- Register with two different passwords: an error
- Register with a 4-letter password: an error
- Register properly, then log in
- Data page: search and sort work
- Dashboard: the filters change the charts
- Manage page: add, edit and delete a row
- Ask AI: gives an answer (or shows the key instructions)
- Three wrong passwords: the account is locked for 3 minutes


## Security

- Passwords are hashed and salted with **bcrypt**; plain-text passwords are never stored.
- Three wrong passwords lock an account for 3 minutes. Attempts are stored in the database, so refreshing the page does not reset them.
- The login gives the same message for a wrong username and a wrong password.
- All SQL uses **parameterised queries** to prevent SQL injection.
- API keys are kept in `.streamlit/secrets.toml`, which is listed in `.gitignore`.
- Protected pages check `st.session_state` and stop with a warning if the user is not logged in.

## Deployment

The app is deployed on **Streamlit Community Cloud**:

1. Push the repository to GitHub.
2. Create a new app at [share.streamlit.io](https://share.streamlit.io) and select `main.py`.
3. Paste `AI_API_KEY = "your-key-here"` under *Settings → Secrets*.

The hosted database is recreated whenever the app restarts, so accounts and edits are not kept. The app reloads the data from `DATA/raw.csv` by itself.

## Author

Siddhant Aarya Kumar · M01154569 · [GitHub](https://github.com/kumarsiddhantaarya-sudo)
Built for **CST1510**, Middlesex University.

## Acknowledgements

- **Data:** [GitHub REST API](https://docs.github.com/en/rest), repositories of the Python organisation. This project is not affiliated with GitHub.
- **Libraries:** [requests](https://docs.python-requests.org/en/latest/index.html), [Streamlit](https://docs.streamlit.io/), [bcrypt](https://pypi.org/project/bcrypt/), [pandas](https://pandas.pydata.org/), [openai](https://pypi.org/project/openai/)
- **Generative AI:** I used Generative AI assistance in the making of my report, and grammar checks. No Generative AI was used in the making of the website.