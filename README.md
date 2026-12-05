# AI Bug Fixer & Tutor

Paste your code, find bugs, get a suggested fix, and learn from an AI tutor that explains every change in **Bengali and English**.

It works in two modes:

- **Offline (no AI key needed):** bug scanner and safe automatic fixes.
- **AI mode (Groq key needed):** AI code fix and AI explanation.

## Screenshots

| Dashboard | Bug Report |
|---|---|
| ![Dashboard](docs/screenshots/dashboard.png) | ![Bug Report](docs/screenshots/bug-report.png) |

| Fixed Code | AI Tutor |
|---|---|
| ![Fixed Code](docs/screenshots/fixed-code.png) | ![AI Tutor](docs/screenshots/ai-tutor.png) |

| Scan History |
|---|
| ![Scan History](docs/screenshots/scan-history.png) |

## Features

- Find bugs in Python, JavaScript, Java, C, C++, HTML and CSS
- Python syntax checking using the `ast` parser
- Safe automatic fixes (smart quotes, missing colons, add/subtract mismatch)
- AI code fix and AI explanation using Groq
- Explanations in Bengali, English or both
- Scan history saved in your browser, with search, export and delete
- Copy and download reports and fixed code
- Compare original and fixed code side by side

## Quick start (Windows)

You need **Python 3.10 or newer**.

1. Double-click `scripts/1_setup_windows.bat` (first time only).
2. Open `backend/.env` and add your Groq API key. A free key is available at https://console.groq.com/keys.
3. Double-click `scripts/2_start_backend_windows.bat`. Keep the window open.
4. Double-click `scripts/3_start_frontend_windows.bat`. The website opens at http://127.0.0.1:5500.

On Mac or Linux, use the `scripts/*_mac_linux.sh` files in the same order.

### Manual setup

```bash
cd backend
python -m venv venv
venv\Scripts\activate          # Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
copy .env.example .env         # Mac/Linux: cp .env.example .env
python app.py
```

In a second terminal, serve the frontend:

```bash
cd frontend
python -m http.server 5500 --bind 127.0.0.1
```

Then open http://127.0.0.1:5500.

> The frontend must run on port `5500` (VS Code Live Server also works).
> To use another address, edit `ALLOWED_ORIGINS` in `backend/config.py` and `API_URL` in `frontend/js/config.js`.

## Configuration

Settings live in `backend/.env`:

| Variable | Default | Meaning |
|---|---|---|
| `GROQ_API_KEY` | none | Your Groq API key (needed for AI features only) |
| `GROQ_MODEL` | `openai/gpt-oss-120b` | Groq model name |
| `FLASK_DEBUG` | `true` | Flask debug mode |
| `ENABLE_CODE_RUNNER` | `false` | Turns on the `/run` endpoint (see Security) |

## Project structure

```
AI-Bug-Fixer-Tutor/
├── README.md
├── .gitignore
├── docs/screenshots/         Images used in this README
├── scripts/                  Double-click start scripts
│
├── backend/                  Python (Flask) API
│   ├── app.py                Starts the server
│   ├── config.py             All settings in one place
│   ├── requirements.txt      Python packages
│   ├── .env.example          Template for your .env
│   ├── routes/               API endpoints
│   │   ├── home_routes.py        GET  /
│   │   ├── analyze_routes.py     POST /analyze, /fix
│   │   ├── ai_routes.py          POST /ai-explain, /ai-fix
│   │   └── run_routes.py         POST /run (disabled by default)
│   ├── services/             Core logic
│   │   ├── bug_scanner.py        Combines scans into one report
│   │   ├── python_scanner.py     Python checks
│   │   ├── generic_scanner.py    JS/Java/C/HTML/CSS checks
│   │   ├── issue_builder.py      Format of one issue
│   │   ├── auto_fixer.py         Safe automatic fixes (no AI)
│   │   ├── ai_tutor.py           Groq AI explain and fix
│   │   └── code_runner.py        Runs Python code
│   ├── utils/validation.py   Input checks
│   └── tests/                Automated tests
│
└── frontend/                 Website (HTML, CSS, JS)
    ├── index.html
    ├── css/                  Styles, split by area
    └── js/                   Scripts, loaded in this order:
        ├── config.js             API address and limits
        ├── state.js              Values that change while running
        ├── utils.js              Copy, download, toast helpers
        ├── ui.js                 Buttons, progress bar, counters
        ├── api.js                Requests to the backend
        ├── tutor-display.js      Bengali / English explanation view
        ├── report.js             Bug report display
        ├── history.js            History saved in the browser
        ├── actions.js            Find Bugs, Fix, AI Fix, AI Explain
        ├── events.js             Connects buttons to functions
        └── main.js               Start point
```

## API endpoints

| Method | Path | What it does |
|---|---|---|
| GET | `/` | Shows that the API is running |
| POST | `/analyze` | Finds bugs (`code`, `language`) |
| POST | `/fix` | Applies safe automatic fixes |
| POST | `/ai-explain` | AI explanation in Bengali and English |
| POST | `/ai-fix` | AI code fix |
| POST | `/run` | Runs Python code (disabled by default) |

## Run the tests

```bash
cd backend
python -m unittest discover -s tests -t .
```

## Security

- Never share or commit `backend/.env`. It holds your private API key, and `.gitignore` keeps it out of Git.
- `/run` executes code on your computer, so it is **off by default**. The website does not use it. Set `ENABLE_CODE_RUNNER=true` only if you understand the risk.
- Code you scan or fix with AI is sent to Groq. Do not paste secrets or private code.

## Limitations

- The scanner uses simple rules, so it can miss bugs and sometimes shows false warnings. Always run your own tests.
- Automatic and AI fixes are suggestions. Review them before using.

## Where to change things

| To change | Edit |
|---|---|
| Python bug rules | `backend/services/python_scanner.py` |
| JS/Java/C bug rules | `backend/services/generic_scanner.py` |
| Automatic fixes | `backend/services/auto_fixer.py` |
| AI prompts | `backend/services/ai_tutor.py` |
| AI model | `GROQ_MODEL` in `backend/.env` |
| New API endpoint | `backend/routes/`, then register it in `backend/app.py` |
| Colors | `frontend/css/base.css` |
| Button behavior | `frontend/js/actions.js` and `frontend/js/events.js` |
